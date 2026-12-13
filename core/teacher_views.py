"""TeacherShell — o'qituvchi paneli view'lari.

Proto: azurelms-proto/teacher/*. Kirish huquqi backoffice bilan bir xil
(is_staff/superuser), lekin ma'lumot ko'lami o'qituvchining O'Z kurslari
bilan cheklanadi: superuser hammasini ko'radi; staff esa faqat o'ziga
instructor sifatida biriktirilgan kurslarni. Biriktirilmagan bo'lsa natija
**bo'sh** — default-deny (`launch-plan/05-launch-ops.md` permission
matritsasi, backlog `A0b`).

Panelning barcha 8 view'i, shu jumladan `get_object_or_404` bilan bitta
attempt/submission ochadigan baholash sahifalari ham, shu yagona
`_teacher_courses()` scope'idan oziqlanadi.
"""
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, F, Max, Prefetch, Q, Sum
from django.db.models.functions import Lower
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from bot.models import TelegramLessonSession
from cohorts.attendance_service import upsert_attendance_and_xp
from cohorts.models import Attendance, Cohort, Enrollment, enrollment_active_access_q
from core.access import teacher_course_queryset
from core.flags import flag_enabled, flags_enabled
from core.frontend_v1 import PLATFORM_CALM_FLAG, render_teacher_v1
from courses.models import (
    AssignmentSubmission,
    Course,
    Exam,
    ExamAttempt,
    Lesson,
    LessonProgress,
)


def _is_teacher(user):
    return user.is_staff or user.is_superuser


def _teacher_courses(user):
    """Canonical teacher scope'ining web adapteri.

    Qoidaning o'zi `core.access.teacher_course_queryset()` da — Telegram bot
    adapteri ham aynan shuni iste'mol qiladi, shuning uchun bu yerda scope
    mantiqi takrorlanmaydi.
    """
    return teacher_course_queryset(user)


def _pending_exam_attempts(courses):
    return (
        ExamAttempt.objects.published_exam().filter(
            exam__course__in=courses,
            is_completed=True,
            is_reviewed=False,
        )
        .select_related("student", "exam", "exam__course")
        .order_by("completed_time")
    )


def _pending_assignment_submissions(courses):
    return (
        AssignmentSubmission.objects.filter(
            assignment__lesson__module__course__in=courses,
            status=AssignmentSubmission.STATUS_PENDING,
        )
        .select_related("student", "assignment", "assignment__lesson__module__course")
        .order_by("submitted_at")
    )


def _base_context(user, active_nav):
    """Har bir teacher sahifasi uchun umumiy kontekst (nav + tekshirish badge)."""
    courses = _teacher_courses(user)
    return {
        "active_nav": active_nav,
        "teacher_courses": courses,
        "grading_pending_count": _pending_exam_attempts(courses).count()
        + _pending_assignment_submissions(courses).count(),
    }


# ---------------------------------------------------------------- dashboard


@login_required
@user_passes_test(_is_teacher)
def teacher_dashboard(request):
    context = _base_context(request.user, "teacher_dashboard")
    courses = context["teacher_courses"]

    cohorts = (
        Cohort.objects.filter(course__in=courses, is_active=True)
        .select_related("course")
        .annotate(
            members_count=Count(
                "members",
                filter=enrollment_active_access_q(prefix="members__"),
                distinct=True,
            )
        )
        .order_by("-start_date")
    )
    students_count = (
        Enrollment.objects.filter(enrollment_active_access_q(), cohort__course__in=courses)
        .values("student_id")
        .distinct()
        .count()
    )

    pending_exams = _pending_exam_attempts(courses)
    pending_assignments = _pending_assignment_submissions(courses)

    context.update(
        {
            "kpis": {
                "cohorts": cohorts.count(),
                "students": students_count,
                "pending_exams": pending_exams.count(),
                "pending_assignments": pending_assignments.count(),
            },
            "cohorts": cohorts[:6],
            "queue_exams": pending_exams[:5],
            "queue_assignments": pending_assignments[:5],
        }
    )
    renderer = flags_enabled("frontend_v1_teacher", PLATFORM_CALM_FLAG)
    if renderer["frontend_v1_teacher"] and renderer[PLATFORM_CALM_FLAG]:
        context["live_session"] = TelegramLessonSession.objects.filter(
            cohort__in=cohorts, status=TelegramLessonSession.STATUS_OPEN,
        ).select_related("cohort", "lesson").order_by("-started_at", "-pk").first()
    return render_teacher_v1(
        request, "teacher/dashboard.html", context,
        enabled=renderer["frontend_v1_teacher"], calm_enabled=renderer[PLATFORM_CALM_FLAG],
    )


# ---------------------------------------------------------------- guruhlar


@login_required
@user_passes_test(_is_teacher)
def teacher_cohorts(request):
    context = _base_context(request.user, "teacher_cohorts")
    cohorts = (
        Cohort.objects.filter(course__in=context["teacher_courses"])
        .select_related("course", "plan")
        .with_seat_metrics()
        .annotate(
            members_count=Count(
                "members",
                filter=enrollment_active_access_q(prefix="members__"),
                distinct=True,
            ),
            pending_count=Count(
                "members",
                filter=Q(members__status=Enrollment.STATUS_PENDING),
                distinct=True,
            ),
            enrollment_count=Count('members', distinct=True),
        )
        .order_by("-is_active", "-start_date")
    )
    query = (request.GET.get("q") or "").strip()[:150]
    status = request.GET.get("status")
    if status not in ("active", "full", "closed"):
        status = ""
    if query:
        cohorts = cohorts.filter(Q(name__icontains=query) | Q(course__title__icontains=query))
    if status == "active":
        cohorts = cohorts.filter(Q(capacity__isnull=True) | Q(occupied_seat_count__lt=F("capacity")), is_active=True)
    elif status == "full":
        cohorts = cohorts.filter(is_active=True, capacity__isnull=False, occupied_seat_count__gte=F("capacity"))
    elif status == "closed":
        cohorts = cohorts.filter(is_active=False)
    context.update(cohorts=cohorts, cohort_query=query, cohort_status=status)
    return render_teacher_v1(request, "teacher/cohorts.html", context)


# ---------------------------------------------------------------- o'quvchilar


@login_required
@user_passes_test(_is_teacher)
def teacher_students(request):
    context = _base_context(request.user, "teacher_students")
    courses = context["teacher_courses"]

    enrollments = (
        Enrollment.objects.filter(cohort__course__in=courses)
        .select_related("student", "cohort", "cohort__course")
        .annotate(
            completed_lessons=Count(
                "lesson_progress",
                filter=Q(lesson_progress__is_completed=True),
                distinct=True,
            ),
            last_activity=Max("lesson_progress__last_accessed_at"),
        )
        .order_by("-joined_at")
    )

    cohort_id = request.GET.get("cohort")
    if cohort_id:
        from courses.submission_service import _positive_id
        cohort = get_object_or_404(Cohort, pk=_positive_id(cohort_id), course__in=courses)
        enrollments = enrollments.filter(cohort=cohort)
        context["selected_cohort_id"] = cohort.pk
        context["directory_cohort"] = cohort

    query = (request.GET.get("q") or "").strip()
    if query:
        enrollments = enrollments.filter(
            Q(student__first_name__icontains=query)
            | Q(student__last_name__icontains=query)
            | Q(student__username__icontains=query)
            | Q(student__email__icontains=query)
        )
        context["search_query"] = query

    lessons_by_course = {
        row["module__course"]: row["total"]
        for row in Lesson.objects.filter(module__course__in=courses)
        .values("module__course")
        .annotate(total=Count("id"))
    }
    sort = request.GET.get("sort")
    if sort == "name":
        enrollments = enrollments.order_by(Lower("student__first_name"), Lower("student__last_name"), "pk")
    elif sort == "inactive":
        enrollments = enrollments.order_by(F("last_activity").asc(nulls_first=True), "pk")
    else:
        sort = "recent"
        enrollments = enrollments.order_by("-joined_at", "-pk")
    context["directory_sort"] = sort
    paginator = Paginator(enrollments, 25)
    page = paginator.get_page(request.GET.get('page'))
    for enrollment in page:
        total = lessons_by_course.get(enrollment.cohort.course_id, 0)
        enrollment.total_lessons = total
        enrollment.progress_percent = (
            int(round(enrollment.completed_lessons / total * 100)) if total else 0
        )

    context["page_obj"] = page
    context["cohort_choices"] = Cohort.objects.filter(course__in=courses).select_related("course").order_by("-start_date")
    context["total_count"] = paginator.count
    return render_teacher_v1(request, "teacher/students.html", context)


# ---------------------------------------------------------------- kontent


@login_required
@user_passes_test(_is_teacher)
def teacher_courses_view(request):
    context = _base_context(request.user, "teacher_courses")
    groups = Cohort.objects.select_related("plan").annotate(
        members_count=Count("members", filter=enrollment_active_access_q(prefix="members__"), distinct=True),
    ).order_by("-is_active", "-start_date", "-pk")
    # NB: lessons_count/students_count Course modelida property — annotate nomi boshqa
    courses = (
        context["teacher_courses"]
        .annotate(
            modules_total=Count("modules", distinct=True),
            lessons_total=Count("modules__lessons", distinct=True),
            students_total=Count(
                "cohorts__members",
                filter=enrollment_active_access_q(prefix="cohorts__members__"),
                distinct=True,
            ),
            exams_total=Count("exams", filter=Q(exams__publication_status=Exam.Publication.PUBLISHED), distinct=True),
        )
        .prefetch_related(Prefetch("cohorts", queryset=groups))
        .order_by("-is_active", "title", 'pk')
    )
    context["courses"] = courses
    return render_teacher_v1(request, "teacher/courses.html", context)


# ---------------------------------------------------------------- tekshirish


@login_required
@user_passes_test(_is_teacher)
def teacher_grading(request):
    context = _base_context(request.user, "teacher_grading")
    courses = context["teacher_courses"]
    context["pending_exams"] = _pending_exam_attempts(courses)
    context["pending_assignments"] = _pending_assignment_submissions(courses)
    context["recently_reviewed"] = (
        ExamAttempt.objects.published_exam().filter(exam__course__in=courses, is_reviewed=True)
        .select_related("student", "exam")
        .order_by("-reviewed_at")[:5]
    )
    if flag_enabled('frontend_v1_teacher'):
        from core.frontend_v1_review import queue_context
        queue_context(request, context)
    return render_teacher_v1(request, "teacher/grading.html", context)


def _clamp_score(raw, maximum):
    try:
        value = Decimal(str(raw).replace(",", "."))
    except (InvalidOperation, ValueError, TypeError):
        return None
    if value < 0:
        value = Decimal("0")
    if value > maximum:
        value = Decimal(maximum)
    return value


@login_required
@user_passes_test(_is_teacher)
@transaction.atomic
def teacher_grade_exam(request, attempt_id):
    context = _base_context(request.user, "teacher_grading")
    attempts = ExamAttempt.objects.published_exam().select_related("student", "exam", "exam__course")
    if request.method == 'POST':
        attempts = attempts.select_for_update(of=('self',))
    attempt = get_object_or_404(
        attempts,
        id=attempt_id,
        exam__course__in=context["teacher_courses"],
        is_completed=True,
    )
    from core.student_support_return import support_return_context
    support_context = support_return_context(request, attempt.student_id, attempt.exam.course_id)
    context.update(support_context)
    review_data = request.POST
    v1_review = flag_enabled('frontend_v1_exam_review')
    if 'support_from' in request.GET and not v1_review and request.method in ('GET', 'HEAD'):
        # A previously opened support link must not enter the legacy GET
        # initializer if the review renderer was switched off in the meantime.
        if support_context:
            messages.info(request, 'Imtihon tekshiruvi hozir yopiq. O‘quvchining saqlangan natijasini shu kartada ko‘rishingiz mumkin.')
            return redirect(support_context['support_return_url'])
        return HttpResponseBadRequest('Bu tekshiruv havolasi eskirgan. O‘quvchi kartasidan qayta oching.')
    if v1_review:
        from core.frontend_v1_exam_review import prepare_review
        review_data, response = prepare_review(request, context, attempt)
        if response is not None:
            return response
    elif request.method == 'POST' and request.POST.get('v1_exam_review') == '1':
        return HttpResponseBadRequest('Yangi ko‘rinish o‘chirilgan. Qayta oching; hech narsa saqlanmadi.')
    attempt.ensure_section_reviews()

    if request.method == "POST":
        # 1) Javob ballari + per-javob izohlar (writing/speaking va h.k.)
        for answer in attempt.answers.select_related("question"):
            score_raw = review_data.get(f"answer_score_{answer.id}")
            feedback_raw = review_data.get(f"answer_feedback_{answer.id}")
            changed = []
            if score_raw not in (None, ""):
                score = _clamp_score(score_raw, answer.question.points)
                if score is not None and score != answer.awarded_score:
                    answer.awarded_score = score
                    answer.is_graded = True
                    changed += ["awarded_score", "is_graded"]
            if feedback_raw is not None and feedback_raw != answer.grader_feedback:
                answer.grader_feedback = feedback_raw
                changed.append("grader_feedback")
            if changed:
                answer.save(update_fields=changed + ["updated_at"])

        # 2) Bo'lim ballari + izohlari
        for review in attempt.section_reviews.select_related("section"):
            score_raw = review_data.get(f"section_score_{review.id}")
            feedback_raw = review_data.get(f"section_feedback_{review.id}")
            changed = []
            if score_raw not in (None, ""):
                score = _clamp_score(score_raw, review.section.max_score)
                if score is not None and score != review.awarded_score:
                    review.awarded_score = score
                    changed.append("awarded_score")
            if feedback_raw is not None and feedback_raw != review.feedback:
                review.feedback = feedback_raw
                changed.append("feedback")
            if changed:
                review.save(update_fields=changed + ["updated_at"])

        # 3) Yakuniy izoh
        review_notes = review_data.get("review_notes")
        if review_notes is not None and review_notes != attempt.review_notes:
            attempt.review_notes = review_notes
            attempt.save(update_fields=["review_notes"])

        # Every successful draft POST advances even for no-op/same-clock ABA;
        # finalize_review advances the same revision for admin publications too.
        if review_data.get('action') != 'finalize':
            attempt.review_revision += 1
            attempt.save(update_fields=['review_revision'])

        if review_data.get("action") == "finalize":
            certificate, created = attempt.finalize_review(reviewed_by=request.user)
            attempt.refresh_from_db()
            note = f"Natija tasdiqlandi: {attempt.score}% — {'o‘tdi' if attempt.passed else 'o‘tmadi'}."
            if created and certificate:
                note += " Sertifikat berildi."
            messages.success(request, note)
            if support_context:
                return redirect(support_context['support_return_url'])
            if v1_review:
                return redirect(request.get_full_path())
            return redirect("teacher_grading")

        messages.success(request, "Baholar saqlandi (hali tasdiqlanmadi).")
        if support_context:
            return redirect(support_context['support_return_url'])
        if v1_review:
            return redirect(request.get_full_path())
        return redirect("teacher_grade_exam", attempt_id=attempt.id)

    # GET — bo'limma-bo'lim ma'lumot yig'ish
    reviews = {review.section_id: review for review in attempt.section_reviews.select_related("section")}
    answers_by_section = {}
    for answer in attempt.answers.select_related("question", "selected_choice", "question__exam_section"):
        answers_by_section.setdefault(answer.question.exam_section_id, []).append(answer)
    reading_totals = {
        row["item__task__section"]: row["total"]
        for row in attempt.reading_responses.values("item__task__section").annotate(total=Sum("awarded_score"))
    }

    sections = []
    for section in attempt.exam.sections.all().order_by("order"):
        review = reviews.get(section.id)
        section_answers = answers_by_section.get(section.id, [])
        manual = section.section_type in {"writing", "speaking"}
        sections.append(
            {
                "section": section,
                "review": review,
                "answers": section_answers,
                "manual": manual,
                "reading_total": reading_totals.get(section.id),
                "has_rich": section.id in reading_totals,
            }
        )

    exam_max = sum(section.max_score for section in attempt.exam.sections.all())
    section_total = attempt.section_reviews.aggregate(total=Sum("awarded_score"))["total"] or 0
    context.update(
        {
            "attempt": attempt,
            "sections": sections,
            "exam_max": exam_max,
            "section_total": section_total,
            "projected_percent": round(section_total / exam_max * 100, 1) if exam_max else 0,
        }
    )
    return render(request, "teacher/grade_exam.html", context)


@login_required
@user_passes_test(_is_teacher)
def teacher_grade_assignment(request, submission_id):
    context = _base_context(request.user, "teacher_grading")
    submission = get_object_or_404(
        AssignmentSubmission.objects.select_related(
            "student", "assignment", "assignment__lesson", "assignment__lesson__module__course"
        ),
        id=submission_id,
        assignment__lesson__module__course__in=context["teacher_courses"],
    )
    from core.student_support_return import support_return_context
    support_context = support_return_context(
        request, submission.student_id, submission.assignment.lesson.module.course_id)
    context.update(support_context)

    if flag_enabled('frontend_v1_teacher'):
        from django.core.exceptions import ValidationError
        from core.frontend_v1_review import AssignmentReviewForm, review_context
        from courses.submission_service import review_assignment_submission

        data = request.POST.copy() if request.method == 'POST' else None
        form = AssignmentReviewForm(data, submission=submission, initial={
            'teacher_feedback': submission.teacher_feedback, 'awarded_xp': submission.awarded_xp,
            'revision': submission.review_revision_token,
        })
        response_status = 200
        if request.method == 'POST':
            response_status = 400
            if form.is_valid():
                try:
                    review_assignment_submission(
                        submission=submission, approved=form.cleaned_data['action'] == 'approve',
                        reviewer=request.user, feedback=form.cleaned_data['teacher_feedback'],
                        awarded_xp=form.cleaned_data['awarded_xp'], request=request,
                        expected_revision=form.cleaned_data['revision'],
                    )
                except ValidationError as exc:
                    # Show the fresh work but preserve the teacher's input. A
                    # new explicit confirmation is required before another POST.
                    submission.refresh_from_db()
                    data['revision'] = submission.review_revision_token
                    data.pop('confirm_review', None)
                    form = AssignmentReviewForm(data, submission=submission)
                    form.is_valid()
                    form.add_error(None, exc)
                    response_status = 409
                else:
                    request.session['frontend_v1_review_saved'] = {
                        'submission_id': submission.pk, 'revision': submission.review_revision_token,
                        'values': {name: request.POST.get(name, '') for name in ('action', 'teacher_feedback', 'awarded_xp')},
                    }
                    messages.success(request, 'Qaror saqlandi. O‘quvchidagi holat va XP yangilandi.')
                    if support_context:
                        return redirect(support_context['support_return_url'])
                    return redirect(request.get_full_path())
            if response_status == 400:
                # Browser validation is not authority; never retain consent
                # through a server validation response.
                form.data = form.data.copy()
                form.data.pop('confirm_review', None)
        review_context(request, context, submission, form)
        return render_teacher_v1(request, 'teacher/grade_assignment.html', context, status=response_status)

    if request.method == "POST":
        if request.POST.get('v1_review') == '1':
            return HttpResponseBadRequest('Yangi ko‘rinish o‘chirilgan. Sahifani qayta oching; qaror saqlanmadi.')
        from courses.submission_service import review_assignment_submission

        xp_raw = request.POST.get("awarded_xp")
        awarded_xp = None
        if xp_raw not in (None, ""):
            try:
                awarded_xp = int(xp_raw)
            except (TypeError, ValueError):
                awarded_xp = None

        action = request.POST.get("action")
        if action not in ('approve', 'revision'):
            return HttpResponseBadRequest('Qaror noto‘g‘ri; hech narsa saqlanmadi.')
        # Hukm, XP va o'quvchiga xabar canonical servisda: XP farq bo'yicha
        # hisoblanadi va shu sababli qayta baholash ikki marta bermaydi.
        review_assignment_submission(
            submission=submission,
            approved=(action == "approve"),
            reviewer=request.user,
            feedback=request.POST.get("teacher_feedback", submission.teacher_feedback),
            awarded_xp=awarded_xp,
            request=request,
        )
        messages.success(
            request,
            "Tasdiqlandi — keyingi dars ochildi." if action == "approve" else "Qayta ishlashga qaytarildi.",
        )
        if support_context:
            return redirect(support_context['support_return_url'])
        return redirect("teacher_grading")

    context["submission"] = submission
    return render(request, "teacher/grade_assignment.html", context)


# ---------------------------------------------------------------- davomat


@login_required
@user_passes_test(_is_teacher)
def teacher_attendance(request):
    from courses.release_service import (
        drip_is_active,
        release_map_for_cohort,
        set_lesson_release,
    )

    context = _base_context(request.user, "teacher_attendance")
    courses = context["teacher_courses"]
    v1_enabled = flag_enabled('frontend_v1_teacher')
    from courses.submission_service import _positive_id
    if request.method == 'POST':
        if not v1_enabled and request.POST.get('v1_attendance') == '1':
            return HttpResponseBadRequest('Yangi ko‘rinish o‘chirilgan. Qayta oching; hech narsa saqlanmadi.')
        for key in ('cohort', 'lesson'):
            if not request.POST.get(key) or (key in request.GET and request.GET[key] != request.POST[key]):
                return HttpResponseBadRequest('Guruh yoki dars manzili mos kelmadi. Hech narsa saqlanmadi.')

    cohorts = list(
        Cohort.objects.filter(course__in=courses, is_active=True)
        .select_related("course")
        .order_by("-start_date")
    )
    context["cohorts"] = cohorts

    cohort = None
    cohort_id = request.POST.get('cohort') if request.method == 'POST' else request.GET.get('cohort')
    if cohort_id is not None:
        cohort = next((c for c in cohorts if c.id == _positive_id(cohort_id)), None)
        if cohort is None:
            raise Http404('Guruh topilmadi.')
    if cohort_id is None and cohorts:
        cohort = cohorts[0]
    context["cohort"] = cohort
    if cohort is None:
        return render_teacher_v1(request, "teacher/attendance.html", context)

    lessons = list(
        Lesson.objects.filter(module__course=cohort.course)
        .select_related("module")
        .order_by("module__order", "order")
    )
    context["lessons"] = lessons

    lesson = None
    lesson_id = request.POST.get('lesson') if request.method == 'POST' else request.GET.get('lesson')
    if lesson_id is not None:
        lesson = next((l for l in lessons if l.id == _positive_id(lesson_id)), None)
        if lesson is None:
            raise Http404('Dars guruh kursida topilmadi.')
    if lesson_id is None and lessons:
        lesson = lessons[0]
    context["lesson"] = lesson

    enrollments = list(
        Enrollment.objects.filter(enrollment_active_access_q(), cohort=cohort)
        .select_related("student")
        .order_by("student__first_name", "student__username")
    )

    if request.method == "POST" and lesson and not v1_enabled:
        valid = dict(Attendance.STATUS_CHOICES)
        today = timezone.localdate()
        # Mavjud yozuvning sanasi saqlanadi: canonical servis
        # `(enrollment, lesson, date)` bo'yicha upsert qiladi, ya'ni sanani
        # bugunga almashtirish o'sha darsga ikkinchi qator qo'shib yuborardi.
        existing_dates = {
            record.enrollment_id: record.date
            for record in Attendance.objects.filter(enrollment__in=enrollments, lesson=lesson)
        }
        marked = 0
        for enrollment in enrollments:
            status = request.POST.get(f"att_{enrollment.id}")
            if status not in valid:
                continue
            # Telegram `/yopish` bilan bitta servis: XP berish, holat
            # o'zgarganda XP farqini to'g'rilash va kunlik faollik seriyasi
            # shu yerda. Ilgari bu yuza `Attendance` ni o'zi yozardi va
            # o'quvchi web orqali belgilansa XP ham, seriya ham olmasdi.
            upsert_attendance_and_xp(
                enrollment=enrollment,
                lesson=lesson,
                date=existing_dates.get(enrollment.id, today),
                status=status,
                marked_by=request.user,
            )
            marked += 1

        # Loyihaning boshidagi kelishuv: jonli dars o'tilib davomat
        # yakunlangach o'sha dars guruhga ochiladi. Ilgari bu ikkita alohida
        # qadam edi — davomat bu yerda, ochish esa boshqa sahifada — va
        # ikkinchisi unutilsa o'quvchi darsni ko'rmasdi.
        # Kelishuv «davomat **yakunlangach**» edi: yarim to'ldirilgan forma
        # darsni ochib yubormasligi kerak, chunki birinchi ochilish qolgan
        # barcha darslarni yopadi. Shuning uchun har bir faol o'quvchida shu
        # dars uchun yozuv borligi tekshiriladi.
        marked_ids = set(
            Attendance.objects.filter(enrollment__in=enrollments, lesson=lesson)
            .values_list("enrollment_id", flat=True)
        )
        attendance_is_complete = bool(enrollments) and all(
            enrollment.id in marked_ids for enrollment in enrollments
        )

        released_note = ""
        if request.POST.get("release_lesson") and not attendance_is_complete:
            released_note = (
                " Dars ochilmadi: davomat to'liq emas — har bir o'quvchi uchun holat tanlang."
            )
        elif request.POST.get("release_lesson"):
            _release, changed = set_lesson_release(
                cohort=cohort, lesson=lesson, released=True, actor=request.user,
                note="Davomat yakunlandi", request=request,
            )
            if changed:
                released_note = " Dars guruhga ochildi."

        messages.success(request, f"Davomat saqlandi ({marked} o'quvchi).{released_note}")
        return redirect(f"{request.path}?cohort={cohort.id}&lesson={lesson.id}")

    current = {}
    if lesson:
        current = {
            record.enrollment_id: record.status
            for record in Attendance.objects.filter(enrollment__in=enrollments, lesson=lesson)
        }

    # Har bir o'quvchining kurs bo'yicha umumiy davomati (belgilanganlar ichida)
    stats = {
        row["enrollment"]: row
        for row in Attendance.objects.filter(enrollment__in=enrollments)
        .values("enrollment")
        .annotate(
            total=Count("id"),
            present=Count("id", filter=Q(status__in=[Attendance.STATUS_PRESENT, Attendance.STATUS_PARTIAL])),
        )
    }
    rows = []
    for enrollment in enrollments:
        stat = stats.get(enrollment.id)
        percent = int(round(stat["present"] / stat["total"] * 100)) if stat and stat["total"] else None
        rows.append(
            {
                "enrollment": enrollment,
                "status": current.get(enrollment.id, ""),
                "percent": percent,
            }
        )
    context["rows"] = rows
    # Ochish holati: allaqachon ochiq bo'lsa taklif qilinmaydi; birinchi
    # ochilish esa butun kursni drip rejimiga o'tkazadi va qolgan darslarni
    # yopadi — buni ogohlantirmasdan qilib bo'lmaydi.
    if lesson:
        releases = release_map_for_cohort(cohort)
        release = releases.get(lesson.id)
        context["lesson_is_released"] = bool(release and release.is_released)
        context["drip_active"] = drip_is_active(cohort, cohort.course)
        context["release_starts_drip"] = not context["drip_active"]
    if v1_enabled:
        from core.frontend_v1_attendance import attendance_page
        return attendance_page(request, context)
    return render(request, "teacher/attendance.html", context)


# ---------------------------------------------------------------- dars ochish


@login_required
@user_passes_test(_is_teacher)
def teacher_release(request):
    """Guruhga dars ochish/yopish.

    Ilgari buni faqat Django admin qila olardi, u esa default o'chiq — ya'ni
    drip-release o'qish tomonida ishlab tursa ham, owner uchun yozish yo'li
    yo'q edi (A3).
    """
    from courses.release_service import drip_is_active, release_map_for_cohort, set_lesson_release

    context = _base_context(request.user, "teacher_release")
    courses = context["teacher_courses"]
    v1_enabled = flag_enabled("frontend_v1_teacher")

    cohorts = list(
        Cohort.objects.filter(course__in=courses, is_active=True)
        .select_related("course")
        .order_by("-start_date")
    )
    context["cohorts"] = cohorts

    cohort = None
    # Reject ambiguous or missing POST targets rather than selecting a different group.
    cohort_id = request.POST.get("cohort") if request.method == "POST" else request.GET.get("cohort")
    if request.method == "POST" and (
        not cohort_id or ("cohort" in request.GET and request.GET["cohort"] != cohort_id)
    ):
        return HttpResponseBadRequest("Guruh manzili mos kelmadi. Guruhni qayta tanlang.")
    try:
        parsed_cohort_id = int(cohort_id)
    except (TypeError, ValueError):
        parsed_cohort_id = None
    if parsed_cohort_id is not None:
        cohort = next((c for c in cohorts if c.id == parsed_cohort_id), None)
    if cohort_id is not None and cohort is None:
        raise Http404("Guruh topilmadi.")
    if cohort_id is None and cohorts:
        cohort = cohorts[0]
    context["cohort"] = cohort
    if cohort is None:
        return render_teacher_v1(request, "teacher/release.html", context, enabled=v1_enabled)

    lessons = list(
        Lesson.objects.filter(module__course=cohort.course)
        .select_related("module")
        .order_by("module__order", "order")
    )

    context["drip_active"] = drip_is_active(cohort, cohort.course)
    confirmation_error = ""
    if v1_enabled and request.method == "POST":
        if request.POST.get("confirm_scope") != "yes":
            confirmation_error = "Guruh, dars va amalni tekshirib, tasdiq belgisini qo‘ying."
        elif not context["drip_active"] and request.POST.get("confirm_impact") != "yes":
            confirmation_error = "Birinchi o‘zgarish qolgan darslarni yopishini tasdiqlang."
        elif len(request.POST.get("note", "")) > 255:
            confirmation_error = "Izoh 255 belgidan oshmasin."

    if request.method == "POST" and not confirmation_error:
        lesson_id = request.POST.get("lesson")
        action = request.POST.get("action")
        lesson = next((l for l in lessons if str(l.id) == str(lesson_id)), None)
        if lesson is None or action not in {"release", "lock"}:
            messages.error(request, "Dars topilmadi yoki amal noto'g'ri.")
            return redirect(f"{request.path}?cohort={cohort.id}")

        _release, changed = set_lesson_release(
            cohort=cohort,
            lesson=lesson,
            released=(action == "release"),
            actor=request.user,
            note=(request.POST.get("note") or "").strip()[:255],
            request=request,
        )
        if changed:
            verb = "ochildi" if action == "release" else "yopildi"
            messages.success(request, f"\"{lesson.title}\" darsi {verb}.")
        else:
            messages.info(request, "Holat allaqachon shunday edi — o'zgarish yozilmadi.")
        return redirect(f"{request.path}?cohort={cohort.id}")

    releases = release_map_for_cohort(cohort)
    context["lesson_rows"] = [
        {
            "lesson": lesson,
            "release": releases.get(lesson.id),
            "is_released": releases[lesson.id].is_released if lesson.id in releases else None,
        }
        for lesson in lessons
    ]
    if v1_enabled:
        data = request.POST if request.method == "POST" else request.GET
        if "lesson" in data or "action" in data:
            target = next((lesson for lesson in lessons if str(lesson.pk) == data.get("lesson")), None)
            if target is None or data.get("action") not in {"release", "lock"}:
                return HttpResponseBadRequest("Dars topilmadi yoki amal noto‘g‘ri.")
            context.update(
                release_target=target,
                release_action=data["action"],
                release_note=request.POST.get("note", ""),
                confirmation_error=confirmation_error,
            )
    return render_teacher_v1(
        request, "teacher/release.html", context, enabled=v1_enabled,
        status=400 if confirmation_error else 200,
    )
