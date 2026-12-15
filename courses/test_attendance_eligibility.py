import uuid

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from cohorts.models import Attendance, Cohort, Enrollment
from core.flags import set_flag
from users.models import Notification

from .completion_service import evaluate_course_completion
from .models import Certificate, Course, Exam, ExamAttempt, Lesson, Module
from .policy_service import check_certificate_policy, check_exam_entry_policy


class AttendanceEligibilityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = get_user_model().objects.create_user(username="attendance-learner")
        cls.course = Course.objects.create(title="Davomatli kurs", certificate_min_attendance_percent=80)
        cls.enrollment = cls.enroll(cls.course, "Joriy guruh")
        module = Module.objects.create(course=cls.course, title="Modul")
        cls.lesson = Lesson.objects.create(module=module, title="1-dars")
        cls.exam = Exam.objects.create(
            title="Yakuniy imtihon", course=cls.course, exam_type="final", weight_percentage=60,
            publication_status=Exam.Publication.PUBLISHED, minimum_attendance_percent=80,
        )

    @classmethod
    def enroll(cls, course, name, *, status=Enrollment.STATUS_ACTIVE):
        cohort = Cohort.objects.create(course=course, name=name, start_date=timezone.localdate())
        return Enrollment.objects.create(student=cls.student, cohort=cohort, status=status)

    def exam_policy(self):
        return check_exam_entry_policy(student=self.student, exam=self.exam)

    def certificate_policy(self):
        return check_certificate_policy(student=self.student, course=self.course)

    def test_no_records_blocks_exam_and_certificate_with_missing_evidence(self):
        for result in (self.exam_policy(), self.certificate_policy()):
            self.assertFalse(result.is_allowed)
            self.assertIsNone(result.metrics.attendance_percent)
            self.assertIn("Davomat hali qayd etilmagan", result.message)

    def test_zero_threshold_does_not_require_attendance(self):
        self.exam.minimum_attendance_percent = 0
        self.course.certificate_min_attendance_percent = 0
        self.assertTrue(self.exam_policy().is_allowed)
        certificate = self.certificate_policy()
        self.assertTrue(certificate.is_allowed)
        self.assertIsNone(certificate.metrics.attendance_percent)

    def test_recorded_absence_and_attendance_keep_existing_percentages(self):
        record = Attendance.objects.create(enrollment=self.enrollment, lesson=self.lesson,
                                           status=Attendance.STATUS_ABSENT)
        for status, percent in (
            (Attendance.STATUS_ABSENT, 0),
            (Attendance.STATUS_PARTIAL, 100),
            (Attendance.STATUS_PRESENT, 100),
        ):
            with self.subTest(status=status):
                Attendance.objects.filter(pk=record.pk).update(status=status)
                for result in (self.exam_policy(), self.certificate_policy()):
                    self.assertEqual(result.metrics.attendance_percent, percent)
                    self.assertEqual(result.is_allowed, percent >= 80)
                    self.assertNotIn("Davomat hali qayd etilmagan", result.message)

    def test_course_history_counts_but_different_course_does_not(self):
        other_course = Course.objects.create(title="Boshqa kurs")
        other_module = Module.objects.create(course=other_course, title="Modul")
        other_lesson = Lesson.objects.create(module=other_module, title="Boshqa dars")
        Attendance.objects.create(enrollment=self.enroll(other_course, "Boshqa kurs guruhi"),
                                  lesson=other_lesson, status=Attendance.STATUS_PRESENT)
        self.assertFalse(self.exam_policy().is_allowed)
        self.assertFalse(self.certificate_policy().is_allowed)
        previous = self.enroll(self.course, "Avvalgi guruh", status=Enrollment.STATUS_EXPIRED)
        Attendance.objects.create(enrollment=previous, lesson=self.lesson, status=Attendance.STATUS_PRESENT)
        self.assertTrue(self.exam_policy().is_allowed)
        self.assertTrue(self.certificate_policy().is_allowed)

    def test_exam_start_denied_in_legacy_and_calm_then_accepted_after_attendance(self):
        self.client.force_login(self.student)
        args = [self.course.pk, self.exam.pk]
        page = reverse("exam_detail", args=args)
        set_flag("frontend_v1_exam_attempt", enabled=False, reason="Sinov")
        self.assertContains(self.client.get(page), "Davomat hali qayd etilmagan")
        response = self.client.post(reverse("api_exam_start", args=args))
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["code"], "attendance_prerequisite")

        set_flag("frontend_v1_exam_attempt", enabled=True, reason="Sinov")
        set_flag("platform_calm_v1", enabled=True, reason="Sinov")
        self.assertContains(self.client.get(page), "Davomat hali qayd etilmagan")
        url = reverse("api_exam_v1", args=args)
        payload = {
            "command": "start", "attempt_id": None, "confirmed": True,
            "operation_id": str(uuid.uuid4()),
            "operation_epoch": self.client.get(url).json()["state"]["operation_epoch"],
        }
        response = self.client.post(url, payload, content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("Davomat hali qayd etilmagan", response.json()["error"])
        self.assertFalse(ExamAttempt.objects.exists())

        Attendance.objects.create(enrollment=self.enrollment, lesson=self.lesson, status=Attendance.STATUS_PRESENT)
        payload["operation_id"] = str(uuid.uuid4())
        self.assertEqual(self.client.post(url, payload, content_type="application/json").status_code, 200)
        self.assertEqual(ExamAttempt.objects.count(), 1)

    def test_certificate_and_promotion_wait_for_evidence(self):
        visa = Exam.objects.create(
            title="Oraliq imtihon", course=self.course, exam_type="visa", weight_percentage=40,
            publication_status=Exam.Publication.PUBLISHED,
        )
        for exam in (visa, self.exam):
            ExamAttempt.objects.create(student=self.student, exam=exam, score=90, passed=True,
                                       is_completed=True, is_reviewed=True)

        def evaluate():
            return evaluate_course_completion(student=self.student, course=self.course)

        self.assertEqual(evaluate(), (None, False, None))
        self.assertFalse(Certificate.objects.exists())
        self.assertFalse(Notification.objects.filter(recipient=self.student).exists())
        self.enrollment.refresh_from_db()
        self.assertEqual(self.enrollment.completion_state, Enrollment.COMPLETION_STATE_IN_PROGRESS)

        Attendance.objects.create(enrollment=self.enrollment, lesson=self.lesson, status=Attendance.STATUS_PRESENT)
        certificate, created, enrollment = evaluate()
        self.assertTrue(created)
        self.assertEqual(enrollment.completion_state, Enrollment.COMPLETION_STATE_PROMOTION_READY)
        self.assertEqual(evaluate()[:2], (certificate, False))
        self.assertEqual(Certificate.objects.count(), 1)
        self.assertEqual(Notification.objects.filter(recipient=self.student).count(), 1)
