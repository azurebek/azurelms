from django.db import transaction
from django.utils import timezone

from .policy_service import check_exam_access_policy, check_exam_entry_policy
from .models import Exam, ExamAttempt


class ExamAttemptStartBlocked(Exception):
    def __init__(self, message, *, code):
        super().__init__(message)
        self.code = code


class ExamAttemptAccessBlocked(Exception):
    def __init__(self, message, *, code):
        super().__init__(message)
        self.code = code


def get_accessible_exam_attempt(*, student, course_id, exam_id):
    """Resolve current own attempt only after the course/access boundary.

    Entry prerequisites are not replayed mid-attempt, but an earlier start
    is not a lasting entitlement after membership is frozen or expires.
    This lookup deliberately does not expire or otherwise mutate a denied attempt.
    """
    exam = Exam.objects.published().filter(pk=exam_id, course_id=course_id).select_related('course').first()
    if exam is None:
        raise ExamAttemptAccessBlocked('Imtihon topilmadi.', code='not_found')
    access = check_exam_access_policy(student=student, exam=exam)
    if not access.is_allowed:
        raise ExamAttemptAccessBlocked(access.message, code=access.code)
    attempt = get_in_progress_exam_attempt(student=student, exam_id=exam.pk)
    if attempt is None:
        raise ExamAttemptAccessBlocked('Faol imtihon urinishi topilmadi.', code='no_attempt')
    return attempt


def can_retake_exam(*, attempt, exam):
    """Presentation eligibility; start_exam_attempt still rechecks entry policy."""
    return bool(attempt and attempt.is_completed and attempt.is_reviewed
                and not attempt.passed and attempt.attempt_number < exam.max_attempts)


def get_latest_exam_attempt(*, student, exam):
    return (
        ExamAttempt.objects.filter(student=student, exam=exam)
        .order_by("-attempt_number", "-id")
        .first()
    )


def get_latest_exam_attempt_for_exam_id(*, student, exam_id):
    return (
        ExamAttempt.objects.filter(student=student, exam_id=exam_id, exam__publication_status=Exam.Publication.PUBLISHED)
        .order_by("-attempt_number", "-id")
        .first()
    )


def get_in_progress_exam_attempt(*, student, exam_id):
    return (
        ExamAttempt.objects.filter(student=student, exam_id=exam_id, is_completed=False)
        .order_by("-attempt_number", "-id")
        .first()
    )


def expire_attempt_if_time_limit_reached(attempt, *, now=None):
    if not attempt or attempt.is_completed:
        return False
    if not attempt.is_time_limit_exceeded(now=now):
        return False
    attempt.submit_for_review(submitted_at=now or timezone.now())
    return True


def start_exam_attempt(*, student, exam):
    policy_result = check_exam_entry_policy(student=student, exam=exam)
    if not policy_result.is_allowed:
        raise ExamAttemptStartBlocked(policy_result.message, code=policy_result.code or "exam_policy")

    now = timezone.now()
    latest_attempt = get_latest_exam_attempt(student=student, exam=exam)
    if latest_attempt:
        if expire_attempt_if_time_limit_reached(latest_attempt, now=now):
            raise ExamAttemptStartBlocked(
                "Oldingi urinish tekshiruv kutilmoqda.",
                code="pending_review",
            )
        if not latest_attempt.is_completed:
            latest_attempt.ensure_section_reviews()
            return latest_attempt, False
        if not latest_attempt.is_reviewed:
            raise ExamAttemptStartBlocked(
                "Oldingi urinish tekshiruv kutilmoqda.",
                code="pending_review",
            )
        if latest_attempt.passed:
            raise ExamAttemptStartBlocked(
                "Siz bu imtihondan allaqachon o'tgansiz.",
                code="already_passed",
            )
        if latest_attempt.attempt_number >= exam.max_attempts:
            raise ExamAttemptStartBlocked(
                "Urinishlar limiti tugagan. Iltimos, ustoz bilan bog'laning.",
                code="attempt_limit_reached",
            )

    with transaction.atomic():
        # Lock a stable row even before the learner has their first attempt.
        from django.contrib.auth import get_user_model
        get_user_model().objects.select_for_update().get(pk=student.pk)
        # The first attempt and metadata authoring share this stable parent
        # lock. Re-read policy after acquiring it: the caller's Exam instance
        # may predate an authoring transaction that just committed.
        exam = Exam.objects.select_for_update().get(pk=exam.pk)
        policy_result = check_exam_entry_policy(student=student, exam=exam)
        if not policy_result.is_allowed:
            raise ExamAttemptStartBlocked(policy_result.message, code=policy_result.code or "exam_policy")
        latest_attempt = (
            ExamAttempt.objects.select_for_update()
            .filter(student=student, exam=exam)
            .order_by("-attempt_number", "-id")
            .first()
        )
        if latest_attempt:
            if not latest_attempt.is_completed:
                latest_attempt.ensure_section_reviews()
                return latest_attempt, False
            if not latest_attempt.is_reviewed:
                raise ExamAttemptStartBlocked(
                    "Oldingi urinish tekshiruv kutilmoqda.",
                    code="pending_review",
                )
            if latest_attempt.passed:
                raise ExamAttemptStartBlocked(
                    "Siz bu imtihondan allaqachon o'tgansiz.",
                    code="already_passed",
                )
            if latest_attempt.attempt_number >= exam.max_attempts:
                raise ExamAttemptStartBlocked(
                    "Urinishlar limiti tugagan. Iltimos, ustoz bilan bog'laning.",
                    code="attempt_limit_reached",
                )
            next_attempt_number = latest_attempt.attempt_number + 1
        else:
            next_attempt_number = 1

        if next_attempt_number > exam.max_attempts:
            raise ExamAttemptStartBlocked('Urinishlar limiti tugagan.', code='attempt_limit_reached')
        attempt = ExamAttempt.objects.create(
            student=student,
            exam=exam,
            attempt_number=next_attempt_number,
        )
        attempt.ensure_section_reviews()
        return attempt, True
