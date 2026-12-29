import json
from urllib.parse import urlencode

from django.core.exceptions import ValidationError
from django.views.generic import ListView, DetailView, View
from django.db.models import F, Max, Prefetch, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.urls import reverse
from django.http import Http404, JsonResponse
from django.utils import timezone

from core.frontend_v1 import FrontendV1Mixin
from core.flags import flag_enabled
from frontend.public_content import EDITORIAL
from frontend.public_v1 import PublicFrontendV1Mixin
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST, require_safe

from .access_service import build_lesson_access_bundle, check_lesson_access
from .catalog import MAX_QUERY_CHARS, CatalogQuery, catalog_queryset, page_links, related_courses
from .public_offer import (
    CHECKOUT, STUDY, build_course_facts, build_offer, build_offers, offer_cta, plan_links,
)

from .models import (
    Assignment,
    AssignmentSubmission,
    Certificate,
    CohortLessonRelease,
    Course,
    Exam,
    ExamSection,
    LessonProgress,
    Lesson,
    Question,
    Choice,
    ReadingItem,
    StudentAnswer,
    ExamAttempt,
    Quiz,
    QuizAnswer,
    QuizAttempt,
)
from cohorts.models import Enrollment, enrollment_active_access_q
from .exam_service import (
    ExamAttemptStartBlocked,
    can_retake_exam,
    expire_attempt_if_time_limit_reached,
    get_latest_exam_attempt,
    get_latest_exam_attempt_for_exam_id,
    start_exam_attempt,
)
from .policy_service import check_exam_entry_policy
from .exam_publication import learner_result
from .exam_api import ExamAPIResponseMixin, ExamRuntimeAccessMixin
from .reading_service import (
    build_reading_section_payload,
    save_reading_response,
    toggle_reading_review_flag,
)
from .exam_section_service import (
    word_count_status,
    build_question_section_payload,
    build_section_payload,
    register_audio_play,
    save_question_answer,
    toggle_question_review_flag,
)


def _safe_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _requested_cohort_id(request):
    return _safe_int(request.GET.get("cohort"))


def _build_url_with_query(base_url, **params):
    query = {key: value for key, value in params.items() if value not in (None, "", [], ())}
    if not query:
        return base_url
    return f"{base_url}?{urlencode(query)}"


def _get_active_enrollment_for_course(user, course, cohort_id=None):
    queryset = (
        Enrollment.objects.filter(
            enrollment_active_access_q(),
            student=user,
            cohort__course=course,
        )
        .select_related("cohort")
        .order_by("-joined_at", "-id")
    )
    if cohort_id:
        selected = queryset.filter(cohort_id=cohort_id).first()
        if selected:
            return selected
    return queryset.first()


#: Mantiq `courses/access_service.py` ga ko'chirildi — u yerdan yozuv
#: yo'llari (vazifa topshirish, quiz baholash) ham chaqira oladi.
#: Bu nom saqlanadi, chunki Telegram adapteri uni shu yerdan import qiladi.
_build_lesson_access_bundle = build_lesson_access_bundle


@login_required
@require_POST
def lesson_completion_view(request, course_id, lesson_id):
    """O'quvchi darsni o'zi tugatilgan deb belgilaydi (yoki belgini oladi).

    Qulf tekshiruvi majburiy: yopiq darsni belgilab bo'lmaydi. Belgi hech
    qanday qulfni ochmaydi va XP bermaydi — u faqat o'quvchining o'z
    hisobidagi foiz.
    """
    from .progress_service import mark_lesson_completed, unmark_lesson_completed

    course = get_object_or_404(Course, id=course_id)
    lesson = get_object_or_404(Lesson, id=lesson_id, module__course=course)
    enrollment = _get_active_enrollment_for_course(
        request.user, course, _requested_cohort_id(request)
    )
    if not enrollment:
        messages.error(request, "Bu kursga faol obuna kerak.")
        return redirect("course_detail", pk=course_id)

    access = check_lesson_access(user=request.user, lesson=lesson, enrollment=enrollment)
    if not access.is_allowed:
        messages.warning(request, access.message or "Bu dars hozircha siz uchun yopiq.")
        return redirect("course_detail", pk=course_id)

    decide = unmark_lesson_completed if request.POST.get("action") == "clear" else mark_lesson_completed
    decision = decide(enrollment, lesson)
    messages.success(request, decision.message)
    study_tab = request.POST.get("tab")
    if study_tab not in {"video", "text", "homework", "quiz", "materials"}:
        study_tab = None
    return redirect(
        _build_url_with_query(
            reverse("lesson_detail", kwargs={"course_id": course_id, "lesson_id": lesson_id}),
            cohort=enrollment.cohort_id,
            tab=study_tab,
        )
    )


class CourseListView(PublicFrontendV1Mixin, ListView):
    """Ochiq katalog: chegaralangan qidiruv, ma'lum filtrlar, barqaror tartib (PUB1.3a)."""

    model = Course
    template_name = 'courses/course_list.html'
    context_object_name = 'courses'
    paginate_by = 8

    def get_queryset(self):
        self.catalog = CatalogQuery.from_params(self.request.GET)
        return catalog_queryset(self.catalog)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        catalog, page_obj = self.catalog, context['page_obj']
        # Karta mavjudlik faktini checkout bilan bir manbadan oladi (PUB1.3b);
        # sahifadagi kurslar soniga bog'liq bo'lmagan 3 so'rov.
        courses = list(page_obj.object_list)
        offers = build_offers(courses)
        for course in courses:
            course.public_offer = offers[course.pk]
        page_obj.object_list = courses
        context.update(
            courses=courses,
            object_list=courses,
            catalog=catalog,
            search_query=catalog.q,
            max_query_chars=MAX_QUERY_CHARS,
            selected_levels=list(catalog.levels),
            level_choices=Course.LEVEL_CHOICES,
            level_links=[
                {'value': value, 'label': label, 'url': catalog.url(levels=(value,)), 'selected': catalog.levels == (value,)}
                for value, label in Course.LEVEL_CHOICES
            ],
            all_levels_url=catalog.url(levels=()),
            current_sort=catalog.sort,
            # Kurs sahifasidagi "Katalogga qaytish" ayni filtr va sahifaga qaytaradi.
            catalog_return_to=catalog.url(page=page_obj.number),
            page_links=page_links(page_obj, catalog) if context['is_paginated'] else [],
            previous_page_url=catalog.url(page=page_obj.number - 1) if page_obj.has_previous() else '',
            next_page_url=catalog.url(page=page_obj.number + 1) if page_obj.has_next() else '',
            active_nav='courses',
        )
        return context


class CourseDetailView(PublicFrontendV1Mixin, DetailView):
    model = Course
    template_name = 'courses/course_detail.html'
    context_object_name = 'course'

    def get_queryset(self):
        return (
            Course.objects.filter(is_active=True)
            .select_related("instructor")
            .prefetch_related("modules__lessons", Prefetch("exams", queryset=Exam.objects.published()))
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        modules = list(self.object.modules.all())
        preview_lesson = next(
            (
                lesson
                for module in modules
                for lesson in module.lessons.all()
            ),
            None,
        )

        context['modules'] = modules
        context['preview_lesson'] = preview_lesson
        context['course_lessons_count'] = self.object.lessons_count
        context['course_students_count'] = self.object.students_count
        context['instructor_course_count'] = (
            self.object.instructor.courses.filter(is_active=True).count()
            if self.object.instructor_id
            else 0
        )
        context['course_exam_count'] = self.object.exams.count()
        if self.request.user.is_authenticated:
            context['is_enrolled'] = Enrollment.objects.filter(
                enrollment_active_access_q(),
                student=self.request.user,
                cohort__course=self.object,
            ).exists()
        else:
            context['is_enrolled'] = False
        # Qabul, tarif va keyingi qadam checkout bilan bir manbadan (PUB1.3b):
        # sahifa “yoziling” desa, checkout ham qabul qiladi.
        offer = build_offer(self.object)
        # Sahifadagi faktlar bitta joydan: 0 yoki bo'sh fakt chiqmaydi (PUB1.3c).
        context['facts'] = build_course_facts(self.object, modules, learners=context['course_students_count'])
        context['offer'] = offer
        context['offer_cta'] = offer_cta(offer, user=self.request.user, is_enrolled=context['is_enrolled'])
        # Mehmon kirish/ro'yxatdan keyin aynan shu kurs checkout'iga qaytadi (PUB1.3d):
        # raw `next` emas, imzoli niyat — kurs, tarif va qabul qaytishda qayta tekshiriladi.
        if not self.request.user.is_authenticated and context['offer_cta'].destination == CHECKOUT:
            from frontend import public_intent

            context['intent_next'] = public_intent.continue_url(public_intent.COURSE_CHECKOUT, course_id=self.object.pk)
        context['offer_plan_links'] = (
            plan_links(offer, course_id=self.object.pk, user=self.request.user)
            if context['offer_cta'].destination != STUDY else []
        )
        context['active_cohort_count'] = offer.active_cohort_count
        context['active_nav'] = 'courses'
        if self.public_renderer == EDITORIAL:
            # Editorial kurs sahifasining "Boshqa kurslar" bandi — katalog qoidasidan (PUBLIC-02 / PE4).
            context['related_courses'] = related_courses(self.object)
        # Voronka o'lchovi uchun (PUB1.8a): mehmonga "hozir yozilib bo'lmaydi" ko'rsatildi — sabab kodi.
        if not self.request.user.is_authenticated and not offer.available:
            self.request.public_unavailable_reason = offer.reason
        return context

class CourseStudyRedirectView(LoginRequiredMixin, View):
    """O'quvchini qayerda to'xtagan bo'lsa, o'sha darsga qaytaradi.

    Ilgari bu yerda faqat `first_accessible_lesson` bor edi — ya'ni 20 ta
    darsni tugatgan odam ham har safar birinchi darsni ochardi. Tanlash
    tartibi endi `courses/resume_service.py` da va u yerda izohlangan.
    """

    def get(self, request, course_id):
        from .resume_service import resume_lesson

        course = get_object_or_404(Course, id=course_id)
        selected_cohort_id = _requested_cohort_id(request)

        enrollment = _get_active_enrollment_for_course(request.user, course, selected_cohort_id)
        if not enrollment:
            messages.warning(request, "Siz ushbu kursga obuna bo'lmagansiz yoki obunangiz faol emas.")
            return redirect('course_detail', pk=course.id)

        lesson, _bundle = resume_lesson(request.user, course, enrollment)
        if lesson is None:
            messages.info(request, "Hozircha siz uchun ochiq dars mavjud emas.")
            return redirect('course_detail', pk=course.id)

        return redirect(
            _build_url_with_query(
                reverse('lesson_detail', kwargs={'course_id': course.id, 'lesson_id': lesson.id}),
                cohort=enrollment.cohort_id,
            )
        )

class LessonDetailView(FrontendV1Mixin, LoginRequiredMixin, DetailView):
    """
    Renders the tabbed interactive study environment for a specific lesson.
    """
    model = Lesson
    template_name = 'courses/lesson_detail.html'
    context_object_name = 'lesson'
    pk_url_kwarg = 'lesson_id'
    frontend_v1_template = 'frontend_v1/lesson.html'
    frontend_v1_title = 'Dars'
    frontend_v1_flag = 'frontend_v1_lesson'

    
    def dispatch(self, request, *args, **kwargs):
        # Override dispatch to block access before hitting get_context_data
        if request.user.is_authenticated:
            course_id = self.kwargs.get("course_id")
            lesson_id = self.kwargs.get("lesson_id")
            course = get_object_or_404(Course, id=course_id)
            selected_cohort_id = _requested_cohort_id(request)

            enrollment = _get_active_enrollment_for_course(request.user, course, selected_cohort_id)
            if 'cohort' in request.GET and flag_enabled('frontend_v1_lesson'):
                from .frontend_v1_practice import practice_enrollment
                enrollment = practice_enrollment(request, course_id)
            if not enrollment:
                messages.error(request, "Siz bu kursning darslarini ko'rish uchun obuna bo'lishingiz kerak.")
                return redirect("course_detail", pk=course_id)
            self._active_enrollment = enrollment
            self._selected_cohort_id = enrollment.cohort_id

            access_bundle = _build_lesson_access_bundle(course, request.user, enrollment)
            self._lesson_access_bundle = access_bundle

            lesson_state = access_bundle["lesson_access_map"].get(lesson_id)
            if lesson_state and not lesson_state["is_accessible"]:
                messages.warning(
                    request,
                    lesson_state["lock_reason"] or "Bu dars hozircha siz uchun yopiq.",
                )
                fallback_lesson = access_bundle["first_accessible_lesson"]
                if fallback_lesson and fallback_lesson.id != lesson_id:
                    return redirect(
                        _build_url_with_query(
                            reverse(
                                "lesson_detail",
                                kwargs={"course_id": course_id, "lesson_id": fallback_lesson.id},
                            ),
                            cohort=enrollment.cohort_id,
                        )
                    )
                return redirect("course_detail", pk=course_id)

            # Ochilgan dars izi qoldiriladi — «Davom etish» shu izdan
            # qayerda to'xtaganini biladi. Belgi qo'yilmaydi.
            lesson = Lesson.objects.filter(
                id=lesson_id, module__course_id=course_id
            ).first()
            if lesson is not None:
                from .progress_service import record_lesson_visit

                record_lesson_visit(enrollment, lesson)
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        # Only allow accessing lessons of the specified course
        course_id = self.kwargs.get('course_id')
        return Lesson.objects.filter(module__course_id=course_id).select_related(
            'module',
            'module__course',
            'module__course__instructor',
        )
        
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        course = self.object.module.course
        user = self.request.user

        enrollment = getattr(self, "_active_enrollment", None)
        if enrollment is None:
            enrollment = _get_active_enrollment_for_course(
                user,
                course,
                getattr(self, "_selected_cohort_id", None) or _requested_cohort_id(self.request),
            )
        active_cohort_id = enrollment.cohort_id if enrollment else getattr(self, "_selected_cohort_id", None)

        # Sahifani ochish tugatilgan degani emas — belgini o'quvchi o'zi
        # qo'yadi (`courses/progress_service.py`). Ilgari ro'yxatni bosib
        # chiqishning o'zi hamma darsni yashil qilib qo'yardi va foiz
        # haqiqatni ko'rsatmasdi.

        access_bundle = getattr(self, "_lesson_access_bundle", None)
        if access_bundle is None:
            access_bundle = _build_lesson_access_bundle(course, user, enrollment)
        lesson_access_map = access_bundle["lesson_access_map"]
        all_lessons = access_bundle["lessons"]

        context['is_enrolled'] = bool(enrollment)
        context['course'] = course
        context['active_enrollment'] = enrollment
        context['active_cohort_id'] = active_cohort_id
        context['cohort_query'] = f"?cohort={active_cohort_id}" if active_cohort_id else ""

        module_queryset = course.modules.all().prefetch_related('lessons')
        if self.frontend_v1_enabled:
            module_queryset = module_queryset.prefetch_related('lessons__assignments', 'lessons__quizzes')
        modules = list(module_queryset)
        course_exams = course.exams.published().order_by('id')
        assignments = list(self.object.assignments.all())
        quizzes = self.object.quizzes.prefetch_related('questions__choices').all()
        current_module = next((module for module in modules if module.id == self.object.module_id), self.object.module)
        module_lessons = list(current_module.lessons.all()) if hasattr(current_module, 'lessons') else [self.object]

        assignment_submissions = {
            submission.assignment_id: submission
            for submission in AssignmentSubmission.objects.filter(
                student=user,
                assignment_id__in=[assignment.id for assignment in assignments],
            ).select_related("reviewed_by")
        }
        for assignment in assignments:
            assignment.current_submission = assignment_submissions.get(assignment.id)

        for module in modules:
            lesson_items = list(module.lessons.all())
            for lesson_item in lesson_items:
                state = lesson_access_map.get(lesson_item.id, {})
                lesson_item.is_locked = not state.get("is_accessible", True)
                lesson_item.lock_reason = state.get("lock_reason", "")
                lesson_item.is_released_for_student = state.get("is_released", True)
            module.lesson_items = lesson_items

        # Kutubxonadan biriktirilgan materiallar. Ro'yxatni servis tayyorlaydi:
        # ko'rinuvchanlik, auditoriya va ochilish vaqti qoidasi bitta joyda
        # (`library/services.py`), fayl esa ruxsat tekshiradigan view orqali
        # beriladi — bu yerdagi ro'yxat himoya emas, ko'rinish.
        from library.services import student_materials

        lesson_materials = student_materials(self.object)

        has_video = bool(self.object.video_url)
        has_content = bool((self.object.content or '').strip())
        has_assignments = bool(assignments)
        has_quizzes = quizzes.exists()
        has_materials = bool(lesson_materials)

        default_tab = None
        if has_video:
            default_tab = 'video'
        elif has_content:
            default_tab = 'text'
        elif has_assignments:
            default_tab = 'homework'
        elif has_quizzes:
            default_tab = 'quiz'
        elif has_materials:
            default_tab = 'materials'

        context['modules'] = modules
        context['course_exams'] = course_exams
        context['assignments'] = assignments
        context['quizzes'] = quizzes
        context['has_video'] = has_video
        context['has_content'] = has_content
        context['has_assignments'] = has_assignments
        context['has_quizzes'] = has_quizzes
        context['lesson_materials'] = lesson_materials
        context['has_materials'] = has_materials
        context['has_course_exams'] = course_exams.exists()
        context['first_course_exam'] = course_exams.first()
        context['default_study_tab'] = default_tab
        context['total_lessons'] = len(all_lessons)
        context['course_module_count'] = len(modules)
        context['current_module'] = current_module
        context['module_lesson_count'] = len(module_lessons)
        context['resource_count'] = (
            int(has_video) + int(has_content) + len(assignments) + quizzes.count() + len(lesson_materials)
        )
        context['practice_count'] = len(assignments) + quizzes.count()
        context['active_nav'] = 'my_courses'
        context['lesson_sections'] = [
            section
            for section in [
                {
                    'key': 'video',
                    'label': 'Videodars',
                    'meta': 'Asosiy video sessiya',
                    'enabled': has_video,
                },
                {
                    'key': 'text',
                    'label': 'Notelar',
                    'meta': 'Matnli bayon va tushuntirishlar',
                    'enabled': has_content,
                },
                {
                    'key': 'homework',
                    'label': 'Vazifa',
                    'meta': f"{len(assignments)} ta topshiriq",
                    'enabled': has_assignments,
                },
                {
                    'key': 'quiz',
                    'label': 'Quiz',
                    'meta': f"{quizzes.count()} ta test bloki",
                    'enabled': has_quizzes,
                },
                {
                    'key': 'materials',
                    'label': 'Materiallar',
                    'meta': f"{len(lesson_materials)} ta fayl",
                    'enabled': has_materials,
                },
            ]
            if section['enabled']
        ]
        requested_tab = self.request.GET.get("tab")
        available_tabs = {section["key"] for section in context["lesson_sections"]}
        if requested_tab in available_tabs:
            context["default_study_tab"] = requested_tab
        context['lesson_section_count'] = len(context['lesson_sections'])
        context["drip_enabled"] = access_bundle["drip_enabled"]
        context["lesson_access_map"] = lesson_access_map
        # Tugma faqat faol obunasi bor o'quvchida ko'rinadi.
        context["enrollment_for_completion"] = enrollment
        context["completed_lesson_ids"] = set(
            LessonProgress.objects.filter(
                enrollment=enrollment,
                lesson__module__course=course,
                is_completed=True,
            ).values_list("lesson_id", flat=True)
        ) if enrollment else set()

        # Oldingi quiz urinishlarini yuklash
        quiz_ids = list(quizzes.values_list('id', flat=True))
        context['quiz_attempts'] = {}
        for attempt in QuizAttempt.objects.filter(student=user, quiz_id__in=quiz_ids).order_by('-completed_at', '-pk'):
            context['quiz_attempts'].setdefault(attempt.quiz_id, attempt)

        # Determine previous and next lessons
        try:
            current_index = all_lessons.index(self.object)
            module_index = module_lessons.index(self.object)

            context['lesson_position'] = current_index + 1
            context['module_lesson_position'] = module_index + 1
            context['course_progress_percent'] = round(((current_index + 1) / max(len(all_lessons), 1)) * 100)
            context['module_progress_percent'] = round(((module_index + 1) / max(len(module_lessons), 1)) * 100)
            
            if current_index > 0:
                previous_lesson = all_lessons[current_index - 1]
                if lesson_access_map.get(previous_lesson.id, {}).get("is_accessible", True):
                    context['prev_lesson'] = previous_lesson
            
            if current_index < len(all_lessons) - 1:
                immediate_next = all_lessons[current_index + 1]
                next_state = lesson_access_map.get(immediate_next.id, {})
                if next_state.get("is_accessible", True):
                    context['next_lesson'] = immediate_next
                else:
                    context["next_lesson_locked"] = True
                    context["next_lesson_lock_reason"] = next_state.get(
                        "lock_reason",
                        "Keyingi dars hozircha yopiq.",
                    )
        except ValueError:
            context['lesson_position'] = 1
            context['module_lesson_position'] = 1
            context['course_progress_percent'] = 100
            context['module_progress_percent'] = 100
            
        if self.frontend_v1_enabled:
            from .frontend_v1_practice import decorate_practice
            decorate_practice(context, self.request)
        return context


class SubmitAssignmentView(LoginRequiredMixin, View):
    def post(self, request, course_id, lesson_id, assignment_id):
        assignment = get_object_or_404(
            Assignment,
            id=assignment_id,
            lesson_id=lesson_id,
            lesson__module__course_id=course_id,
        )
        course = assignment.lesson.module.course
        selected_cohort_id = _requested_cohort_id(request)
        enrollment = _get_active_enrollment_for_course(request.user, course, selected_cohort_id)
        v1 = flag_enabled('frontend_v1_lesson')
        if v1:
            from .frontend_v1_practice import practice_enrollment
            enrollment = practice_enrollment(request, course_id)
        redirect_url = _build_url_with_query(
            reverse('lesson_detail', kwargs={'course_id': course_id, 'lesson_id': lesson_id}),
            tab='homework',
            cohort=enrollment.cohort_id if enrollment else selected_cohort_id,
        )

        if not enrollment:
            messages.error(request, "Vazifa yuborish uchun faol obuna kerak.")
            return redirect("course_detail", pk=course_id)

        # Mantiq courses/submission_service.py da — Telegram bot ham shuni chaqiradi.
        from courses.submission_service import submit_assignment

        result = submit_assignment(
            user=request.user,
            assignment=assignment,
            answer_text=request.POST.get("answer_text") or "",
            attachment=request.FILES.get("attachment"),
            enrollment=enrollment,
            replace_review=not v1 or request.POST.get('replace_review') == 'yes',
        )
        if not result.ok:
            if v1:
                from .frontend_v1_practice import form_error
                return form_error(request, lesson=assignment.lesson, enrollment=enrollment,
                                  kind='assignment', record_id=assignment.pk, message=result.message,
                                  answer_text=request.POST.get('answer_text', ''))
            messages.error(request, result.message)
            return redirect(redirect_url)

        messages.success(
            request,
            result.message,
        )
        return redirect(redirect_url)

class ExamCenterView(FrontendV1Mixin, LoginRequiredMixin, ListView):
    """O'quvchining faol kurslaridagi imtihonlar markazi (AppShell 'Imtihon').

    Eski stub `exam:` app o'rnini bosadi — haqiqiy courses exam oqimiga ulaydi.
    """
    model = Exam
    template_name = 'courses/exam_center.html'
    frontend_v1_template = 'frontend_v1/exams/center.html'
    frontend_v1_flag = 'frontend_v1_exams'
    frontend_v1_title = 'Imtihonlar'
    context_object_name = 'exams'

    def get_queryset(self):
        from django.db.models import Count
        user = self.request.user
        course_ids = (
            Enrollment.objects.filter(enrollment_active_access_q(), student=user)
            .values_list('cohort__course_id', flat=True)
            .distinct()
        )
        exams = list(
            Exam.objects.published().filter(course_id__in=course_ids)
            .select_related('course')
            .annotate(
                section_count=Count('sections', distinct=True),
                attempts_used=Count('attempts', filter=Q(attempts__student=user), distinct=True),
            )
            .order_by('course__title', 'exam_type', 'id')
        )
        latest_by_exam = {}
        for attempt in ExamAttempt.objects.filter(student=user, exam__in=exams).select_related('result_publication').order_by('exam_id', '-attempt_number', '-id'):
            latest_by_exam.setdefault(attempt.exam_id, attempt)
        for exam in exams:
            exam.latest_attempt = latest_by_exam.get(exam.id)
            exam.latest_result = learner_result(exam.latest_attempt)
            exam.attempts_left = max(exam.max_attempts - exam.attempts_used, 0)
        return exams

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['active_nav'] = 'exam_center' if self.frontend_v1_enabled else 'exam'
        return context


class ExamDetailView(FrontendV1Mixin, LoginRequiredMixin, DetailView):
    model = Exam
    template_name = 'courses/exam_detail.html'
    frontend_v1_template = 'frontend_v1/exams/attempt.html'
    frontend_v1_flag = 'frontend_v1_exam_attempt'
    frontend_v1_title = 'Imtihon topshirish'
    context_object_name = 'exam'
    pk_url_kwarg = 'exam_id'

    def render_to_response(self, context, **response_kwargs):
        response = super().render_to_response(context, **response_kwargs)
        if self.frontend_v1_enabled:
            # Only this renderer needs local File/MediaRecorder blob previews.
            response._csp_replace = {'media-src': ["'self'", 'blob:']}
        return response

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            course_id = self.kwargs.get('course_id')
            exam_id = self.kwargs.get('exam_id')
            is_enrolled = Enrollment.objects.filter(
                enrollment_active_access_q(),
                student=request.user,
                cohort__course_id=course_id,
            ).exists()
            if not is_enrolled:
                messages.error(request, "Siz bu imtihonni ko'rish uchun kursga obuna bo'lishingiz kerak.")
                return redirect('course_detail', pk=course_id)
                
            attempt = get_latest_exam_attempt_for_exam_id(student=request.user, exam_id=exam_id)
            if attempt and attempt.is_completed:
                # Reading retake instructions is not starting a new attempt.
                # Explicit POST via the existing start API remains authoritative.
                exam = get_object_or_404(self.get_queryset(), pk=exam_id)
                if request.GET.getlist('retake') != ['1'] or not can_retake_exam(attempt=attempt, exam=exam):
                    return redirect('exam_result', course_id=course_id, exam_id=exam_id)
                
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        course_id = self.kwargs.get('course_id')
        return Exam.objects.published().filter(course_id=course_id)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        course = self.object.course
        user = self.request.user
        
        is_enrolled = Enrollment.objects.filter(
            enrollment_active_access_q(),
            student=user,
            cohort__course=course,
        ).exists()
        
        context['is_enrolled'] = is_enrolled
        context['course'] = course
        context['modules'] = course.modules.all().prefetch_related('lessons')
        context['course_exams'] = course.exams.published().order_by('id')
        context['sections'] = self.object.sections.all().order_by('order')
        
        latest_attempt = get_latest_exam_attempt(student=user, exam=self.object)
        context['my_attempt'] = latest_attempt
        if latest_attempt:
            context['remaining_attempts'] = max(self.object.max_attempts - latest_attempt.attempt_number, 0)
        else:
            context['remaining_attempts'] = self.object.max_attempts
        entry_policy = check_exam_entry_policy(student=user, exam=self.object) if is_enrolled else None
        context['exam_entry_policy'] = entry_policy
        context['can_start_exam'] = bool(entry_policy and entry_policy.is_allowed)

        if self.frontend_v1_enabled:
            from .exam_attempt_v1 import exam_snapshot
            from .models import ExamActionGate
            from django.contrib.auth import get_user_model
            from django.db import transaction
            from django.utils.crypto import salted_hmac
            with transaction.atomic():
                get_user_model().objects.select_for_update().get(pk=user.pk)
                ExamActionGate.objects.get_or_create(student=user, exam=self.object)
                if latest_attempt:
                    latest_attempt = ExamAttempt.objects.select_for_update().get(pk=latest_attempt.pk)
                    expire_attempt_if_time_limit_reached(latest_attempt)
                state = exam_snapshot(self.object, latest_attempt, self.request)
            context['attempt_state'] = state
            context['can_start_exam'] = context['can_start_exam'] and context['remaining_attempts'] > 0
            context['active_nav'] = 'exam_center'
            context['attempt_config'] = {
                'url': reverse('api_exam_v1', args=[course.pk, self.object.pk]),
                'scope': salted_hmac('exam-draft', f'{user.pk}:{self.request.session.session_key}:{self.object.pk}').hexdigest(),
                'state': state,
            }
            context['attempt_started'] = bool(latest_attempt and not latest_attempt.is_completed)
            context['attempt_closed'] = bool(latest_attempt and latest_attempt.is_completed and self.request.GET.get('retake') != '1')
            return context

        # exam-shell.js uchun runtime konfiguratsiya (json_script orqali xavfsiz uzatiladi)
        from django.middleware.csrf import get_token

        exam = self.object
        sections = list(context['sections'])
        context['exam_config'] = {
            'csrf': get_token(self.request),
            'urls': {
                'start': reverse('api_exam_start', args=[course.id, exam.id]),
                'save': reverse('api_exam_save', args=[course.id, exam.id]),
                'audioUpload': reverse('api_exam_audio_upload', args=[course.id, exam.id]),
                'audioPlay': reverse('api_exam_audio_play', args=[course.id, exam.id]),
                'reviewFlag': reverse('api_exam_review_flag', args=[course.id, exam.id]),
                'blur': reverse('api_exam_blur', args=[course.id, exam.id]),
                'submit': reverse('api_exam_submit', args=[course.id, exam.id]),
                'result': reverse('exam_result', args=[course.id, exam.id]),
                'center': reverse('exam_center'),
                # JS '/0/' ni haqiqiy section id bilan almashtiradi
                'sectionState': reverse('api_exam_section_state', args=[course.id, exam.id, 0]),
            },
            'sections': [
                {
                    'id': section.id,
                    'title': section.title,
                    'type': section.section_type,
                    'typeLabel': section.get_section_type_display(),
                    'timeLimit': section.time_limit_minutes,
                }
                for section in sections
            ],
        }

        return context

class ExamResultView(FrontendV1Mixin, LoginRequiredMixin, DetailView):
    model = Exam
    template_name = 'courses/exam_result.html'
    frontend_v1_template = 'frontend_v1/exams/result.html'
    frontend_v1_flag = 'frontend_v1_exams'
    frontend_v1_title = 'Imtihon natijasi'
    context_object_name = 'exam'
    pk_url_kwarg = 'exam_id'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            course_id = self.kwargs.get('course_id')
            exam_id = self.kwargs.get('exam_id')
            is_enrolled = Enrollment.objects.filter(
                enrollment_active_access_q(),
                student=request.user,
                cohort__course_id=course_id,
            ).exists()
            if not is_enrolled:
                messages.error(request, "Iltimos, kursga a'zo bo'ling.")
                return redirect('course_detail', pk=course_id)
                
            if not self.get_queryset().filter(pk=exam_id).exists():
                raise Http404
            attempt = get_latest_exam_attempt_for_exam_id(student=request.user, exam_id=exam_id)
            if not attempt or not attempt.is_completed:
                return redirect('exam_detail', course_id=course_id, exam_id=exam_id)
                
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        course_id = self.kwargs.get('course_id')
        return Exam.objects.published().filter(course_id=course_id)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        course = self.object.course
        context['course'] = course
        context['modules'] = course.modules.all().prefetch_related('lessons')
        context['course_exams'] = course.exams.published().order_by('id')
        
        attempt = get_latest_exam_attempt(student=self.request.user, exam=self.object)
        context['attempt'] = attempt
        context['course_certificate'] = None
        if attempt and attempt.is_reviewed and attempt.passed:
            context['course_certificate'] = Certificate.objects.filter(
                student=self.request.user,
                course=course,
            ).first()
        context['remaining_attempts'] = max(
            self.object.max_attempts - (attempt.attempt_number if attempt else 0),
            0,
        )
        context['can_retake'] = can_retake_exam(attempt=attempt, exam=self.object)

        context['active_nav'] = 'exam_center' if self.frontend_v1_enabled else 'exam'
        context['result'] = result = learner_result(attempt)
        context['result_passing_score'] = result['passing_score'] if result['passing_score'] is not None else self.object.passing_score
        context['section_reviews'] = result['section_reviews']
        context['feedback_answers'] = result['feedback_answers']
        context['duration_minutes'] = None
        if attempt:
            if attempt.completed_time and attempt.start_time:
                context['duration_minutes'] = max(
                    int((attempt.completed_time - attempt.start_time).total_seconds() // 60), 0
                )
        return context

    def render_to_response(self, context, **response_kwargs):
        from django.utils.cache import patch_cache_control
        response = super().render_to_response(context, **response_kwargs)
        patch_cache_control(response, private=True, no_store=True)
        return response

class StartExamView(ExamAPIResponseMixin, LoginRequiredMixin, View):
    def post(self, request, course_id, exam_id):
        exam = get_object_or_404(Exam.objects.published(), pk=exam_id, course_id=course_id)

        try:
            attempt, created = start_exam_attempt(student=request.user, exam=exam)
        except ExamAttemptStartBlocked as exc:
            status_code = 403 if exc.code == "not_enrolled" else 400
            return JsonResponse({'error': str(exc), 'code': exc.code}, status=status_code)

        deadline = attempt.get_deadline()
        return JsonResponse(
            {
                'status': 'success',
                'attempt_id': attempt.id,
                'attempt_number': attempt.attempt_number,
                'start_time': attempt.start_time.isoformat(),
                'created': created,
                'time_limit_minutes': attempt.time_limit_minutes,
                'deadline': deadline.isoformat() if deadline else None,
                'remaining_attempts': max(exam.max_attempts - attempt.attempt_number, 0),
            }
        )


def _exam_content_file(request, course_id, exam_id, file_field):
    from core.access import teacher_course_queryset
    from core.private_media_views import serve_private_file
    from .exam_service import ExamAttemptAccessBlocked, get_accessible_exam_attempt

    editor = (request.user.is_staff or request.user.is_superuser) and teacher_course_queryset(request.user).filter(pk=course_id).exists()
    if not editor:
        try:
            attempt = get_accessible_exam_attempt(student=request.user, course_id=course_id, exam_id=exam_id)
        except ExamAttemptAccessBlocked:
            raise Http404 from None
        if attempt.is_time_limit_exceeded():
            raise Http404
    return serve_private_file(request, file_field, inline=True)


@login_required
@require_safe
def exam_listening_audio(request, course_id, exam_id, section_id):
    section = get_object_or_404(
        ExamSection, pk=section_id, exam_id=exam_id, exam__course_id=course_id, section_type="listening",
    )
    return _exam_content_file(request, course_id, exam_id, section.listening_audio)


@login_required
@require_safe
def exam_diagram_image(request, course_id, exam_id, task_id):
    from .models import ReadingTask

    task = get_object_or_404(
        ReadingTask, pk=task_id, section__exam_id=exam_id, section__exam__course_id=course_id,
        task_type="diagram_label",
    )
    return _exam_content_file(request, course_id, exam_id, task.diagram_image)


class ExamSectionStateView(ExamRuntimeAccessMixin, View):
    def get(self, request, course_id, exam_id, section_id):
        section = get_object_or_404(ExamSection, id=section_id, exam_id=exam_id)
        attempt = self.exam_attempt
        if not attempt:
            return JsonResponse({'error': 'Faol imtihon urinishi topilmadi.'}, status=404)
        if expire_attempt_if_time_limit_reached(attempt):
            return JsonResponse(
                {'error': 'Imtihon vaqti tugadi. Urinish tekshiruvga yuborildi.'},
                status=400,
            )
        payload = build_section_payload(attempt=attempt, section=section)
        return JsonResponse({'status': 'success', **payload})


class SaveExamAnswerView(ExamRuntimeAccessMixin, View):
    def post(self, request, course_id, exam_id):
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': "JSON formati noto'g'ri."}, status=400)

        if not isinstance(data, dict) or 'audio_key' in data:
            return JsonResponse({'error': "Javob formati noto'g'ri. Audio faylni yuklash endpointidan foydalaning."}, status=400)

        try:
            attempt = self.exam_attempt
            if not attempt:
                return JsonResponse({'error': 'Faol imtihon urinishi topilmadi.'}, status=404)
            if expire_attempt_if_time_limit_reached(attempt):
                return JsonResponse(
                    {'error': 'Imtihon vaqti tugadi. Urinish tekshiruvga yuborildi.'},
                    status=400,
                )

            reading_item_id = data.get('reading_item_id')
            if reading_item_id not in (None, ""):
                item = ReadingItem.objects.select_related('task__section').filter(id=reading_item_id).first()
                if not item or item.task.section.exam_id != attempt.exam_id:
                    raise Http404("Reading item topilmadi.")
                response = save_reading_response(attempt=attempt, item=item, payload=data)
                payload = build_reading_section_payload(attempt=attempt, section=item.task.section)
                return JsonResponse(
                    {
                        'status': 'success',
                        'section_state': payload['state'],
                        'saved_response': {
                            'item_id': response.item_id,
                            'is_flagged_for_review': response.is_flagged_for_review,
                        },
                    }
                )

            question = get_object_or_404(Question, id=_safe_int(data.get('question_id')), exam_section__exam_id=exam_id)
            answer = save_question_answer(attempt=attempt, question=question, payload=data)
            response_payload = {
                'status': 'success',
                'saved_answer': {
                    'question_id': answer.question_id,
                    'is_flagged_for_review': answer.is_flagged_for_review,
                    'word_count': answer.word_count,
                    'word_count_status': word_count_status(question, answer.word_count),
                },
            }
            if question.exam_section_id:
                response_payload['section_state'] = build_question_section_payload(
                    attempt=attempt, section=question.exam_section
                )['state']
            return JsonResponse(response_payload)
        except Http404 as exc:
            return JsonResponse({'error': str(exc)}, status=404)
        except (ValidationError, ValueError) as exc:
            message = exc.message if isinstance(exc, ValidationError) and hasattr(exc, "message") else str(exc)
            if isinstance(exc, ValidationError) and exc.messages:
                message = exc.messages[0]
            return JsonResponse({'error': message}, status=400)


class ToggleExamReviewFlagView(ExamRuntimeAccessMixin, View):
    def post(self, request, course_id, exam_id):
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': "JSON formati noto'g'ri."}, status=400)

        if not isinstance(data, dict):
            return JsonResponse({'error': "JSON obyekt yuborilishi shart."}, status=400)
        attempt = self.exam_attempt
        if not attempt:
            return JsonResponse({'error': 'Faol imtihon urinishi topilmadi.'}, status=404)
        if expire_attempt_if_time_limit_reached(attempt):
            return JsonResponse(
                {'error': 'Imtihon vaqti tugadi. Urinish tekshiruvga yuborildi.'},
                status=400,
            )

        reading_item_id = data.get("reading_item_id")
        question_id = data.get("question_id")

        try:
            if reading_item_id not in (None, ""):
                item = ReadingItem.objects.select_related('task__section').get(id=reading_item_id)
                if item.task.section.exam_id != attempt.exam_id:
                    raise Http404("Reading item topilmadi.")
                response = toggle_reading_review_flag(attempt=attempt, item=item, flagged=data.get("flagged"))
                payload = build_reading_section_payload(attempt=attempt, section=item.task.section)
                return JsonResponse(
                    {
                        'status': 'success',
                        'is_flagged_for_review': response.is_flagged_for_review,
                        'section_state': payload['state'],
                    }
                )
            if question_id not in (None, ""):
                question = get_object_or_404(Question, id=_safe_int(question_id), exam_section__exam_id=exam_id)
                answer = toggle_question_review_flag(attempt=attempt, question=question, flagged=data.get("flagged"))
                section_state = {}
                if question.exam_section_id:
                    section_state = build_question_section_payload(attempt=attempt, section=question.exam_section)['state']
                return JsonResponse(
                    {
                        'status': 'success',
                        'is_flagged_for_review': answer.is_flagged_for_review,
                        'section_state': section_state,
                    }
                )
            return JsonResponse({'error': "reading_item_id yoki question_id yuborilishi shart."}, status=400)
        except Http404 as exc:
            return JsonResponse({'error': str(exc)}, status=404)
        except (ReadingItem.DoesNotExist, ValidationError) as exc:
            message = exc.messages[0] if isinstance(exc, ValidationError) and exc.messages else str(exc)
            return JsonResponse({'error': message}, status=400)

class RegisterAudioPlayView(ExamRuntimeAccessMixin, View):
    """Listening audiosi tinglanishini qayd qiladi va tinglash limitini server tomonda majburlaydi."""
    def post(self, request, course_id, exam_id):
        attempt = self.exam_attempt
        if not attempt:
            return JsonResponse({'error': 'Faol imtihon urinishi topilmadi.'}, status=404)
        if expire_attempt_if_time_limit_reached(attempt):
            return JsonResponse(
                {'error': 'Imtihon vaqti tugadi. Urinish tekshiruvga yuborildi.'},
                status=400,
            )
        try:
            data = json.loads(request.body or '{}')
        except json.JSONDecodeError:
            data = {}
        if not isinstance(data, dict):
            return JsonResponse({'error': "JSON obyekt yuborilishi shart."}, status=400)
        section = get_object_or_404(ExamSection, id=_safe_int(data.get('section_id')), exam_id=exam_id)
        try:
            result = register_audio_play(attempt=attempt, section=section)
        except ValidationError as exc:
            message = exc.messages[0] if getattr(exc, 'messages', None) else str(exc)
            return JsonResponse({'error': message}, status=400)
        return JsonResponse(
            {'status': 'success' if result['allowed'] else 'limit_reached', **result},
            status=200 if result['allowed'] else 403,
        )


class UploadExamAudioView(ExamRuntimeAccessMixin, View):
    """Speaking yozuvini qabul qiladi → storage'ga (S3/Spaces yoki local) saqlaydi →
    StudentAnswer.audio_key'ga biriktiradi. Speaking topshirishning yetishmayotgan halqasi.

    Hajm va format chegaralari `core.upload_validation` dagi `audio` profilida."""

    def post(self, request, course_id, exam_id):
        attempt = self.exam_attempt
        if not attempt:
            return JsonResponse({'error': 'Faol imtihon urinishi topilmadi.'}, status=404)
        if expire_attempt_if_time_limit_reached(attempt):
            return JsonResponse(
                {'error': 'Imtihon vaqti tugadi. Urinish tekshiruvga yuborildi.'},
                status=400,
            )

        question = get_object_or_404(Question, id=_safe_int(request.POST.get('question_id')), exam_section__exam_id=exam_id)

        upload = request.FILES.get('audio')
        if not upload:
            return JsonResponse({'error': "Audio fayl yuborilmadi."}, status=400)
        from .exam_section_service import save_exam_audio
        try:
            answer = save_exam_audio(attempt=attempt, question=question, upload=upload,
                                     current_question_id=request.POST.get('current_question_id'))
        except (ValidationError, ValueError) as exc:
            message = exc.messages[0] if isinstance(exc, ValidationError) and getattr(exc, 'messages', None) else str(exc)
            return JsonResponse({'error': message}, status=400)

        response_payload = {
            'status': 'success',
            'audio_url': answer.audio_playback_url,
            'saved_answer': {
                'question_id': answer.question_id,
                'audio_url': answer.audio_playback_url,
                'is_flagged_for_review': answer.is_flagged_for_review,
            },
        }
        if question.exam_section_id:
            response_payload['section_state'] = build_question_section_payload(
                attempt=attempt, section=question.exam_section
            )['state']
        return JsonResponse(response_payload)


class LogBlurWarningView(ExamRuntimeAccessMixin, View):
    def post(self, request, course_id, exam_id):
        attempt = self.exam_attempt
        if not attempt:
            return JsonResponse({'error': 'Faol imtihon urinishi topilmadi.'}, status=404)
        if expire_attempt_if_time_limit_reached(attempt):
            return JsonResponse(
                {'error': 'Imtihon vaqti tugadi. Urinish tekshiruvga yuborildi.'},
                status=400,
            )
        # `attempt.save()` (update_fields'siz) **butun qatorni** eskirgan
        # nusxadan qayta yozardi. Blur hodisasi oynadan chiqishda otiladi,
        # ya'ni u imtihonni topshirish bilan deyarli bir vaqtda kelishi
        # mumkin: topshiruv `is_completed`, `completed_time` va `score` ni
        # yozib bo'lgach, yo'lda qolgan blur so'rovi o'sha qatorni eski
        # qiymatlar bilan bosib ketardi — tugallangan imtihon `in progress`
        # ga qaytib, ball nolga tushardi.
        #
        # Endi faqat bitta ustun, faqat bazada oshiriladi.
        ExamAttempt.objects.filter(pk=attempt.pk).update(
            blur_warnings=F('blur_warnings') + 1
        )
        attempt.refresh_from_db(fields=['blur_warnings'])
        return JsonResponse({'status': 'logged', 'warnings': attempt.blur_warnings})

class SubmitExamView(ExamRuntimeAccessMixin, View):
    def post(self, request, course_id, exam_id):
        attempt = self.exam_attempt
        if not attempt:
            return JsonResponse({'error': 'Faol imtihon urinishi topilmadi.'}, status=404)
        if expire_attempt_if_time_limit_reached(attempt):
            return JsonResponse(
                {'error': 'Imtihon vaqti tugadi. Urinish tekshiruvga yuborildi.'},
                status=400,
            )
        attempt.submit_for_review()

        # Imtihonni topshirish — malakali kunlik faollik.
        from users.streak import record_activity
        record_activity(request.user)

        return JsonResponse({'status': 'success', 'pending_review': True})

class SubmitQuizView(LoginRequiredMixin, View):
    """Dars ichidagi quiz javoblarni qabul qilish va natija hisoblash.

    Baholash mantig'i courses/submission_service.grade_quiz da — Telegram bot
    ham xuddi shu servisni chaqiradi (bitta qoida, bitta XP hisobi).
    """
    def post(self, request, course_id, lesson_id, quiz_id):
        quiz = get_object_or_404(Quiz, id=quiz_id, lesson_id=lesson_id, lesson__module__course_id=course_id)

        native = request.content_type in ('application/x-www-form-urlencoded', 'multipart/form-data')
        if native:
            if not flag_enabled('frontend_v1_lesson'):
                return JsonResponse({'error': 'Yangi dars ko‘rinishi o‘chirilgan. Sahifani qayta oching.'}, status=400)
            from .frontend_v1_practice import form_error, practice_enrollment
            enrollment = practice_enrollment(request, course_id)
            answers = {key.removeprefix('answer_'): value for key, value in request.POST.items() if key.startswith('answer_')}
            question_count = quiz.questions.count()
            if len(answers) < question_count and request.POST.get('accept_incomplete') != 'yes':
                return form_error(request, lesson=quiz.lesson, enrollment=enrollment, kind='quiz',
                                  record_id=quiz.pk, answers=answers,
                                  message='Barcha savolga javob bering yoki javobsiz savollar uchun tasdiqni belgilang.')
        else:
            enrollment = None

            try:
                data = json.loads(request.body)
                answers = data.get('answers', {})  # {question_id: choice_id}
            except (json.JSONDecodeError, AttributeError, UnicodeDecodeError):
                return JsonResponse({'error': "Noto'g'ri ma'lumot formati."}, status=400)
            if 'cohort' in request.GET:
                from .frontend_v1_practice import practice_enrollment
                enrollment = practice_enrollment(request, course_id)

        from courses.submission_service import grade_quiz

        result = grade_quiz(user=request.user, quiz=quiz, answers=answers, enrollment=enrollment)
        if not result.ok:
            if native:
                return form_error(request, lesson=quiz.lesson, enrollment=enrollment, kind='quiz',
                                  record_id=quiz.pk, answers=answers, message=result.message)
            status = 403 if result.code == 'no_access' else 400
            return JsonResponse({'error': result.message}, status=status)

        if native:
            messages.success(request, f'Quiz tekshirildi: {result.score}%. Qo‘shilgan XP: {result.xp_earned}.')
            return redirect(_build_url_with_query(
                reverse('lesson_detail', kwargs={'course_id': course_id, 'lesson_id': lesson_id}),
                cohort=enrollment.cohort_id, tab='quiz',
            ) + f'#quiz-{quiz.pk}')

        return JsonResponse({
            'status': 'success',
            'score': result.score,
            'total_correct': result.total_correct,
            'total_questions': result.total_questions,
            'xp_earned': result.xp_earned,
            'attempt_xp': result.attempt_xp,
            'results': result.results,
        })

from .frontend_v1_certificates import CertificateV1Mixin


def _legacy_certificate_response(request, certificate):
    """Eski `AZ-…` havolani egasi yoki xodim bo'lmagan odam ochdi (PUB1.5d).

    ID'da o'quvchi va kurs raqami bor, qolgani taxmin qilinadi — shuning uchun bu
    yerda to'liq hujjat (ball, daraja, o'qituvchi) emas, yangi tekshiruvdagi ayni
    minimal ko'rinish. O'tish davri owner flagida (`certificate_legacy_public_view`);
    yopilgach va yo'q/yashirin ID uchun — bir xil "topilmadi". Noto'g'ri ID
    yangi tekshiruv bilan bir hisoblagichda cheklanadi.
    """
    from core.flags import flag_enabled
    from users import auth_abuse

    from . import certificate_verifier as verifier

    template = "courses/certificate_verify.html"
    decision = auth_abuse.certificate_verify_blocked(request)
    if not decision.allowed:
        response = render(request, template, {"blocked_message": decision.message}, status=429)
        return auth_abuse.apply_throttle_headers(response, decision)
    if certificate is None:
        auth_abuse.record_certificate_verify_miss(request)
        return render(request, template, {"result": None}, status=404)
    result = verifier.project(certificate) if flag_enabled("certificate_legacy_public_view") else None
    if result is None:
        return render(request, template, {"result": None}, status=404)
    verifier.record_legacy_public_view()
    return render(request, template, {"result": result, "legacy_link": True})


class CertificateDetailView(CertificateV1Mixin, DetailView):
    """To'liq sertifikat hujjati (chop etish) — egasi va xodimlarga.

    Boshqalar eski havola bilan faqat minimal tasdiqni ko'radi (PUB1.5d,
    `_legacy_certificate_response`); yangi ochiq tekshiruv — `certificate_verify`.
    """
    model = Certificate
    template_name = 'courses/certificate.html'
    certificate_v1_template = 'frontend_v1/certificates/detail.html'
    context_object_name = 'certificate'

    def get(self, request, *args, **kwargs):
        from . import certificate_verifier as verifier

        certificate = (
            Certificate.objects.select_related('student', 'course', 'course__instructor')
            .filter(certificate_id=kwargs.get('certificate_id')).first()
        )
        if certificate is None or not verifier.can_view_document(request.user, certificate):
            return _legacy_certificate_response(request, certificate)
        self.object = certificate
        return self.render_to_response(self.get_context_data(object=certificate))

    def get_context_data(self, **kwargs):
        from . import certificate_verifier as verifier

        context = super().get_context_data(**kwargs)
        context['auto_print'] = self.request.GET.get('download') == '1'
        # Chop etilgan hujjatdagi tekshiruv havolasi — yangi tasodifiy kod (flag yoqilgan bo'lsa).
        context['certificate_verify_url'] = verifier.verify_url(self.object)
        return context


class CertificateAppendixView(LoginRequiredMixin, CertificateV1Mixin, DetailView):
    """Ballar ilovasi (imtihon natijalari) — faqat sertifikat egasi va xodimlarga (PUB1.5d).

    Ilgari aniq ID bilan har kimga ochiq edi. Mehmon kirish sahifasiga, boshqa
    foydalanuvchi "topilmadi"ga tushadi (sertifikat borligi ham bilinmaydi).
    """
    model = Certificate
    template_name = 'courses/certificate_appendix.html'
    certificate_v1_template = 'frontend_v1/certificates/appendix.html'
    context_object_name = 'certificate'

    def get_object(self, queryset=None):
        from . import certificate_verifier as verifier

        certificate_id = self.kwargs.get('certificate_id')
        certificate = get_object_or_404(Certificate, certificate_id=certificate_id)
        if not verifier.can_view_document(self.request.user, certificate):
            raise Http404
        return certificate

    def get_context_data(self, **kwargs):
        from . import certificate_verifier as verifier

        context = super().get_context_data(**kwargs)
        certificate = self.object
        context['certificate_verify_url'] = verifier.verify_url(certificate)
        from .models import ExamAttempt

        reviewed_attempts = (
            ExamAttempt.objects.published_exam()
            .filter(
                student=certificate.student,
                exam__course=certificate.course,
                is_reviewed=True,
            )
            .select_related('exam', 'result_publication')
            .order_by('exam__exam_type', 'exam__title')
        )
        context['reviewed_attempts'] = reviewed_attempts
        for attempt in reviewed_attempts:
            attempt.published_result = learner_result(attempt)
        context['auto_print'] = self.request.GET.get('download') == '1'
        return context


@require_safe
def certificate_verify(request, token):
    """Sertifikatni tasodifiy kod bilan ochiq tekshirish (PUB1.5c).

    Owner qarorigacha o'chiq (`certificate_public_verifier`) — ayni "topilmadi" 404
    (imkoniyat borligi ham bilinmaydi). Yo'q, yashirin va noto'g'ri kod bir xil 404;
    ular IP bo'yicha sanaladi, kod esa hech qayerga yozilmaydi. Sarlavhalar (noindex/noarchive, no-store,
    same-origin referrer) route siyosatidan — `frontend/public_response.py`.
    """
    from core.flags import flags_enabled
    from users import auth_abuse

    from . import certificate_verifier as verifier

    enabled = flags_enabled("certificate_public_verifier", "platform_calm_v1", "public_lojuvard_v1")
    template = (["frontend_v1/calm/public/certificate_verify.html", "courses/certificate_verify.html"]
                if enabled["platform_calm_v1"] else "courses/certificate_verify.html")
    if enabled["public_lojuvard_v1"]:
        template = "frontend_v1/lojuvard/certificate_verify.html"
    if not enabled["certificate_public_verifier"]:
        return render(request, template, {"result": None}, status=404)
    decision = auth_abuse.certificate_verify_blocked(request)
    if not decision.allowed:
        response = render(request, template, {"blocked_message": decision.message}, status=429)
        return auth_abuse.apply_throttle_headers(response, decision)
    result = verifier.lookup(token)
    if result is None:
        auth_abuse.record_certificate_verify_miss(request)
    return render(request, template, {"result": result}, status=200 if result else 404)


@login_required
@require_safe
def public_intent_continue(request):
    """Auth tugagach imzoli niyat bo'yicha kursga yoki uning checkout'iga qaytaradi (PUB1.3d).

    Hech narsa yozmaydi (ikki marta bosish ham xavfsiz). Yaroqsiz yoki eskirgan
    havola — katalog va tushunarli xabar; ochiq redirect yoki 500 yo'q.
    """
    from frontend import public_intent

    from .public_offer import resolve_purchase_intent

    try:
        intent = public_intent.read(request.GET.get(public_intent.PARAM, ""))
    except public_intent.InvalidIntent as exc:
        public_intent.record(outcome=f"invalid_{exc.reason}")
        messages.info(request, public_intent.INVALID_MESSAGES.get(exc.reason, public_intent.DEFAULT_INVALID_MESSAGE))
        return redirect("courses")
    resolution = resolve_purchase_intent(intent, user=request.user)
    public_intent.record(outcome=resolution.outcome, intent=intent)
    request.public_intent_outcome = resolution.outcome  # voronka o'lchovi uchun (PUB1.8a)
    if resolution.message:
        messages.info(request, resolution.message)
    return redirect(resolution.url)
