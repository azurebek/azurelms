from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from bot.routers.workspace import render_courses_overview
from bot.services import student_overview
from cohorts.models import Attendance, Cohort, Enrollment
from core.flags import set_flag
from courses.models import CohortLessonRelease, Course, Lesson, LessonProgress, Module
from courses.progress_service import lesson_completion_percent
from users.models import UserOnboarding


class DashboardProgressTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.student = users.create_user(username="progress-learner", email="progress-learner@example.test")
        cls.teacher = users.create_user(username="progress-teacher", email="progress-teacher@example.test", is_staff=True)
        cls.course = Course.objects.create(title="Turk tili", instructor=cls.teacher)
        cohort = Cohort.objects.create(course=cls.course, name="Sinov guruhi", start_date=timezone.localdate())
        cls.enrollment = Enrollment.objects.create(student=cls.student, cohort=cohort, status=Enrollment.STATUS_ACTIVE)
        module = Module.objects.create(course=cls.course, title="Darslar")
        cls.finished = Lesson.objects.create(module=module, title="Tugatilgan")
        cls.attended_only = Lesson.objects.create(module=module, title="Davomat bor")
        cls.not_started = Lesson.objects.create(module=module, title="Hali ochilmagan")
        LessonProgress.objects.create(enrollment=cls.enrollment, lesson=cls.finished, is_completed=True)
        LessonProgress.objects.create(enrollment=cls.enrollment, lesson=cls.attended_only, is_completed=False)
        for lesson, offset in ((cls.finished, 0), (cls.attended_only, 0), (cls.attended_only, 1)):
            Attendance.objects.create(enrollment=cls.enrollment, lesson=lesson, status=Attendance.STATUS_PARTIAL,
                                      date=timezone.localdate() - timedelta(days=offset))
        # Release state must not remove prior progress. A foreign lesson must not enter it.
        CohortLessonRelease.objects.create(cohort=cohort, lesson=cls.finished, is_released=False)
        other = Course.objects.create(title="Boshqa kurs")
        other_module = Module.objects.create(course=other, title="Boshqa modul")
        foreign = Lesson.objects.create(module=other_module, title="Begona dars")
        LessonProgress.objects.create(enrollment=cls.enrollment, lesson=foreign, is_completed=True)

    def test_completion_matches_across_renderers_and_adapters(self):
        self.client.force_login(self.student)
        for v1, calm in ((False, False), (True, False), (True, True)):
            with self.subTest(v1=v1, calm=calm):
                set_flag("frontend_v1_learning", enabled=v1, reason="Sinov")
                set_flag("platform_calm_v1", enabled=calm, reason="Sinov")
                response = self.client.get(reverse("dashboard"))
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.context["completed_lessons_count"], 1)
                self.assertEqual(response.context["attended_sessions_count"], 3)
                self.assertContains(response, "3 ta qatnashilgan mashg‘ulot")
                for key in ("total_hours", "study_hours", "average_progress"):
                    self.assertNotIn(key, response.context)
                surfaces = (
                    response.context["primary_enrollment"],
                    self.client.get(reverse("my_courses")).context["enrollments"][0],
                    self.client.get(reverse("bot:miniapp_courses")).context["enrollments"][0],
                )
                for row in surfaces:
                    self.assertEqual(
                        (row.dashboard_completed_lessons, row.dashboard_total_lessons, row.dashboard_progress),
                        (1, 3, 33),
                    )
        items = student_overview(self.student)
        self.assertEqual((items[0]["completed"], items[0]["total"], items[0]["progress"]), (1, 3, 33))
        self.assertIn("33% (1/3 dars tugatilgan)", render_courses_overview(items))
        self.client.force_login(self.teacher)
        directory = self.client.get(reverse("teacher_students"))
        self.assertEqual(directory.status_code, 200)
        row = directory.context["page_obj"][0]
        self.assertEqual((row.completed_lessons, row.total_lessons, row.progress_percent), (1, 3, 33))

    def test_attendance_without_completion_stays_zero(self):
        self.client.force_login(self.student)
        LessonProgress.objects.filter(enrollment=self.enrollment, lesson=self.finished).update(is_completed=False)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["completed_lessons_count"], 0)
        self.assertEqual(response.context["primary_enrollment"].dashboard_progress, 0)
        self.assertEqual(response.context["attended_sessions_count"], 3)

    def test_all_lessons_completed_has_no_effect_on_academic_outcome(self):
        LessonProgress.objects.filter(enrollment=self.enrollment, lesson=self.attended_only).update(is_completed=True)
        LessonProgress.objects.create(enrollment=self.enrollment, lesson=self.not_started, is_completed=True)
        self.client.force_login(self.student)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["completed_lessons_count"], 3)
        self.assertEqual(response.context["primary_enrollment"].dashboard_progress, 100)
        self.assertEqual(response.context["certificates_count"], 0)
        self.enrollment.refresh_from_db()
        self.assertEqual(self.enrollment.completion_state, Enrollment.COMPLETION_STATE_IN_PROGRESS)

    def test_zero_curriculum_has_no_progress_percent(self):
        Lesson.objects.filter(module__course=self.course).delete()
        self.client.force_login(self.student)
        set_flag("frontend_v1_learning", enabled=True, reason="Sinov")
        for calm in (False, True):
            set_flag("platform_calm_v1", enabled=calm, reason="Sinov")
            response = self.client.get(reverse("dashboard"))
            self.assertContains(response, "Kursda darslar hali yo‘q")
            self.assertIsNone(response.context["primary_enrollment"].dashboard_progress)
            self.assertNotContains(response, 'value="None"')
            courses = self.client.get(reverse("my_courses"))
            self.assertContains(courses, "darslar hali yo‘q" if not calm else "Darslar hali yo‘q")
            self.assertEqual(courses.context["count_completed"], 0)
            self.assertNotContains(courses, 'value="None"')
        self.assertIn("Kursda darslar hali yo‘q", render_courses_overview(student_overview(self.student)))
        self.assertEqual(lesson_completion_percent(199, 200), 99)
        self.assertEqual(lesson_completion_percent(200, 200), 100)

    def test_profiles_omit_estimated_time_and_label_self_report(self):
        self.client.force_login(self.student)
        onboarding = UserOnboarding.objects.create(user=self.student, current_level=UserOnboarding.LEVEL_UNKNOWN)
        for v1, calm in ((False, False), (True, False), (True, True)):
            set_flag("frontend_v1_account", enabled=v1, reason="Sinov")
            set_flag("platform_calm_v1", enabled=calm, reason="Sinov")
            response = self.client.get(reverse("profile"))
            self.assertContains(response, "Belgilanmagan")
            self.assertNotContains(response, "Soat o")
            self.assertNotIn("total_hours", response.context)
        onboarding.current_level = UserOnboarding.LEVEL_B1
        onboarding.save(update_fields=["current_level"])
        for name in ("profile", "bot:miniapp_profile"):
            response = self.client.get(reverse(name))
            self.assertContains(response, "O‘zingiz bildirgan daraja")
            self.assertContains(response, "B1")
