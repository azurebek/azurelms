from dataclasses import dataclass, field

from django.db.models import Count, Q

from cohorts.models import Attendance, Enrollment

from .models import Assignment, AssignmentSubmission, Exam, ExamAttempt, Lesson, LessonProgress


def _safe_percent(done, total):
    if total <= 0:
        return 100
    return int(round((done / total) * 100))


@dataclass
class CourseProgressMetrics:
    total_lessons: int = 0
    completed_lessons: int = 0
    lesson_completion_percent: int = 100
    total_assignments: int = 0
    approved_assignments: int = 0
    assignment_completion_percent: int = 100
    total_attendance_records: int = 0
    attended_records: int = 0
    attendance_percent: int | None = None


@dataclass
class PolicyCheckResult:
    is_allowed: bool
    code: str = ""
    message: str = ""
    metrics: CourseProgressMetrics | None = None
    reasons: list[str] = field(default_factory=list)


def build_course_progress_metrics(*, student, course):
    total_lessons = Lesson.objects.filter(module__course=course).count()
    completed_lessons = (
        LessonProgress.objects.filter(
            enrollment__student=student,
            enrollment__cohort__course=course,
            is_completed=True,
        )
        .values("lesson_id")
        .distinct()
        .count()
    )

    total_assignments = Assignment.objects.filter(lesson__module__course=course).count()
    approved_assignments = (
        AssignmentSubmission.objects.filter(
            student=student,
            assignment__lesson__module__course=course,
            status=AssignmentSubmission.STATUS_APPROVED,
        )
        .values("assignment_id")
        .distinct()
        .count()
    )

    attendance = Attendance.objects.filter(
        enrollment__student=student,
        enrollment__cohort__course=course,
    ).aggregate(
        total=Count("pk"),
        attended=Count("pk", filter=Q(status__in=(Attendance.STATUS_PRESENT, Attendance.STATUS_PARTIAL))),
    )
    total_attendance_records = attendance["total"]
    attended_records = attendance["attended"]

    return CourseProgressMetrics(
        total_lessons=total_lessons,
        completed_lessons=completed_lessons,
        lesson_completion_percent=_safe_percent(completed_lessons, total_lessons),
        total_assignments=total_assignments,
        approved_assignments=approved_assignments,
        assignment_completion_percent=_safe_percent(approved_assignments, total_assignments),
        total_attendance_records=total_attendance_records,
        attended_records=attended_records,
        attendance_percent=(
            _safe_percent(attended_records, total_attendance_records) if total_attendance_records else None
        ),
    )


def _attendance_requirement_message(*, required_percent, metrics):
    if not required_percent:
        return ""
    if metrics.attendance_percent is None:
        return "Davomat hali qayd etilmagan. Ustozingiz bilan bog‘laning."
    if metrics.attendance_percent < required_percent:
        return f"Davomat kamida {required_percent}% bo‘lishi kerak."
    return ""


def check_exam_access_policy(*, student, exam):
    """Current membership gate shared by entry and every attempt API request."""
    if not exam.is_published:
        return PolicyCheckResult(False, "not_found", "Imtihon topilmadi.")
    has_access = (
        Enrollment.objects.with_active_access()
        .filter(student=student, cohort__course=exam.course)
        .exists()
    )
    if not has_access:
        return PolicyCheckResult(
            is_allowed=False,
            code="not_enrolled",
            message="Siz ushbu kursga faol obuna bilan biriktirilmagansiz.",
        )
    return PolicyCheckResult(is_allowed=True)


def check_exam_entry_policy(*, student, exam):
    access = check_exam_access_policy(student=student, exam=exam)
    if not access.is_allowed:
        return access

    if exam.prerequisite_exam_id:
        prerequisite_passed = ExamAttempt.objects.filter(
            student=student,
            exam=exam.prerequisite_exam,
            exam__publication_status=Exam.Publication.PUBLISHED,
            passed=True,
            is_reviewed=True,
        ).exists()
        if not prerequisite_passed:
            return PolicyCheckResult(
                is_allowed=False,
                code="prerequisite_exam",
                message=(
                    f"Avval {exam.prerequisite_exam.title} imtihonidan muvaffaqiyatli o'tishingiz kerak."
                ),
            )

    needs_metrics = any(
        [
            exam.requires_all_assignments_approved,
            exam.minimum_lesson_completion_percent,
            exam.minimum_attendance_percent,
        ]
    )
    metrics = build_course_progress_metrics(student=student, course=exam.course) if needs_metrics else None

    if exam.requires_all_assignments_approved and metrics and metrics.approved_assignments < metrics.total_assignments:
        return PolicyCheckResult(
            is_allowed=False,
            code="assignment_prerequisite",
            message="Imtihonni boshlashdan oldin kurs assignmentlari tasdiqlanishi kerak.",
            metrics=metrics,
        )

    if exam.minimum_lesson_completion_percent and metrics:
        if metrics.lesson_completion_percent < exam.minimum_lesson_completion_percent:
            return PolicyCheckResult(
                is_allowed=False,
                code="lesson_completion_prerequisite",
                message=(
                    f"Imtihon uchun kamida {exam.minimum_lesson_completion_percent}% lesson completion talab qilinadi."
                ),
                metrics=metrics,
            )

    if metrics:
        attendance_message = _attendance_requirement_message(
            required_percent=exam.minimum_attendance_percent, metrics=metrics,
        )
        if attendance_message:
            return PolicyCheckResult(False, "attendance_prerequisite", attendance_message, metrics=metrics)

    return PolicyCheckResult(is_allowed=True, metrics=metrics)


def check_certificate_policy(*, student, course):
    metrics = build_course_progress_metrics(student=student, course=course)
    reasons = []

    if course.certificate_requires_all_assignments_approved and (
        metrics.approved_assignments < metrics.total_assignments
    ):
        reasons.append("Barcha assignmentlar hali tasdiqlanmagan.")

    if (
        course.certificate_min_lesson_completion_percent
        and metrics.lesson_completion_percent < course.certificate_min_lesson_completion_percent
    ):
        reasons.append(
            f"Lesson completion kamida {course.certificate_min_lesson_completion_percent}% bo'lishi kerak."
        )

    attendance_message = _attendance_requirement_message(
        required_percent=course.certificate_min_attendance_percent, metrics=metrics,
    )
    if attendance_message:
        reasons.append(attendance_message)

    return PolicyCheckResult(
        is_allowed=not reasons,
        code="certificate_policy" if reasons else "",
        metrics=metrics,
        reasons=reasons,
        message=" ".join(reasons),
    )
