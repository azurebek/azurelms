from django.test import TestCase
from django.urls import reverse

from aicontrol.models import SystemAuditEvent
from core.flags import set_flag
from courses.exam_authoring_service import exam_revision, save_exam
from courses.models import Exam, ExamActionGate, ExamActionReceipt, ExamAttempt, ExamSectionAttemptState, Question
from courses.test_exam_authoring_service import AuthoringFixture


class ExamLifecycleTests(AuthoringFixture, TestCase):
    def setUp(self):
        super().setUp()
        self.draft, self.draft_section, _ = save_exam(
            actor=self.teacher, course_id=self.course.pk, data=self.payload(title="Sinov qoralamasi"),
            expected_revision=exam_revision(self.teacher, self.course),
        )
        self.editor_url = reverse("backoffice_exam_edit", args=[self.draft.pk])
        self.check_url = self.editor_url + "?view=check"

    def test_draft_is_private_in_both_renderers_and_attempt_apis(self):
        self.assertEqual(self.draft.publication_status, Exam.Publication.DRAFT)
        self.client.force_login(self.student)
        ids = [self.course.pk, self.draft.pk]
        for renderer in (False, True):
            set_flag("frontend_v1_exam_attempt", enabled=renderer, reason="Draft access test")
            self.assertNotContains(self.client.get(reverse("exam_center")), self.draft.title)
            self.assertEqual(self.client.get(reverse("exam_detail", args=ids)).status_code, 404)
            self.assertEqual(self.client.get(reverse("exam_result", args=ids)).status_code, 404)
            self.assertEqual(self.client.get(reverse("api_exam_v1", args=ids)).status_code, 404)
        for endpoint in ("api_exam_start", "api_exam_save", "api_exam_audio_upload",
                         "api_exam_audio_play", "api_exam_review_flag", "api_exam_blur", "api_exam_submit"):
            with self.subTest(endpoint=endpoint):
                self.assertEqual(self.client.post(reverse(endpoint, args=ids)).status_code, 404)
        self.assertEqual(self.client.get(reverse("api_exam_section_state", args=[*ids, self.draft_section.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("api_exam_v1", args=ids), {}, content_type="application/json").status_code, 404)
        for model in (ExamActionGate, ExamActionReceipt, ExamAttempt, ExamSectionAttemptState):
            self.assertFalse(model.objects.exists(), model.__name__)
        response = self.client.get(reverse("course_detail", args=[self.course.pk]))
        self.assertEqual(response.context["course_exam_count"], 1)

    def test_preview_and_checked_publication_use_existing_learner_flow(self):
        self.client.force_login(self.teacher)
        self.assertContains(self.client.get(self.check_url), "Bo‘limga kamida bitta savol qo‘shing.")
        payload = {"action": "publish", "confirmed": "yes", "editor_revision": exam_revision(self.teacher, self.course, self.draft)}
        self.assertEqual(self.client.post(self.check_url, payload).status_code, 400)
        Question.objects.create(exam_section=self.draft_section, text="Yozma savol", points=20)
        preview = self.client.get(self.editor_url + "?view=preview")
        self.assertContains(preview, "Yozma savol")
        self.assertContains(preview, "Turkcha javobingiz")
        self.assertIn("no-store", preview["Cache-Control"])
        for model in (ExamActionGate, ExamActionReceipt, ExamAttempt, ExamSectionAttemptState):
            self.assertFalse(model.objects.exists(), model.__name__)
        payload["editor_revision"] = self.client.get(self.check_url).context["editor_revision"]
        self.assertEqual(self.client.post(self.check_url, {**payload, "confirmed": ""}).status_code, 400)
        self.assertEqual(self.client.post(self.check_url, payload).status_code, 302)
        self.assertEqual(self.client.post(self.check_url, payload).status_code, 409)
        self.draft.refresh_from_db()
        self.assertTrue(self.draft.is_published)
        self.assertIsNotNone(self.draft.published_at)
        self.assertEqual(SystemAuditEvent.objects.filter(action="exam.publish").count(), 1)
        self.client.force_login(self.student)
        self.assertContains(self.client.get(reverse("exam_center")), self.draft.title)
        self.assertEqual(self.client.post(reverse("api_exam_start", args=[self.course.pk, self.draft.pk])).status_code, 200)

    def test_other_teacher_cannot_check_preview_or_publish(self):
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(self.check_url).status_code, 404)
        self.assertEqual(self.client.get(self.editor_url + "?view=preview").status_code, 404)
        self.assertEqual(self.client.post(self.check_url, {"action": "publish", "confirmed": "yes"}).status_code, 404)
