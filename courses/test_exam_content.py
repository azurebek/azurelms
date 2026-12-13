from io import BytesIO
from tempfile import TemporaryDirectory
from urllib.parse import urlencode

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from core.flags import set_flag
from courses.exam_authoring_service import exam_revision, publish_exam
from courses.exam_content_service import change_exam_content
from courses.exam_readiness import exam_readiness_errors
from courses.exam_section_service import save_exam_audio, save_question_answer
from courses.exam_service import start_exam_attempt
from courses.models import Exam, ExamAttempt, ExamSection, ReadingItem, ReadingOption, ReadingPassage, ReadingTask
from courses.reading_service import save_reading_response
from courses.test_exam_authoring_service import AuthoringFixture


class ExamContentTests(AuthoringFixture, TestCase):
    def setUp(self):
        super().setUp()
        self.draft = Exam.objects.create(
            course=self.course, title="Reading va listening", exam_type="visa", weight_percentage=40,
        )
        self.url = reverse("backoffice_exam_edit", args=[self.draft.pk])
        private_root = self.enterContext(TemporaryDirectory())
        self.enterContext(self.settings(PRIVATE_MEDIA_ROOT=private_root))

    def save_node(self, kind, data, *, section=None, parent=None, row=None, files=None):
        self.draft.refresh_from_db()
        result = change_exam_content(
            actor=self.teacher, course_id=self.course.pk, exam_id=self.draft.pk,
            expected_revision=exam_revision(self.teacher, self.course, self.draft), kind=kind,
            section_id=section.pk if section else None, parent_id=parent.pk if parent else None,
            row_id=row.pk if row else None, action="save", data=data, files=files,
        )
        self.draft.refresh_from_db()
        return result

    def editor(self, kind, **ids):
        return self.url + "?" + urlencode({"view": "content", "kind": kind, **ids})

    def test_all_eight_task_types_can_be_authored_previewed_and_graded(self):
        performances = []
        listening_bytes = b"RIFF\x10\x00\x00\x00WAVEfmt " + b"\x00" * 32
        for order, section_type in enumerate(("reading", "listening")):
            with self.subTest(section=section_type):
                audio = {"audio_upload": SimpleUploadedFile(
                    "listening.wav", listening_bytes, content_type="audio/wav",
                )} if section_type == "listening" else None
                section = self.save_node("section", {
                    "section_type": section_type, "title": section_type, "instructions": "Soruları cevaplayın.",
                    "max_score": 8, "time_limit_minutes": 20, "order": order, "audio_play_limit": 2,
                }, files=audio)
                passage = self.save_node("passage", {
                    "title": f"{section_type} metni", "body": "<p>İstanbul güzel bir şehirdir.</p>",
                    "paragraph_labels": "A, B", "order": 0,
                }, section=section)
                self.assertEqual(passage.paragraph_labels, ["A", "B"])
                for index, (task_type, _) in enumerate(ReadingTask.TASK_TYPES):
                    variant = {
                        "matching": "matching_headings", "text_input": "short_answer",
                        "structured_gap_fill": "table_completion", "diagram_label": "diagram_labels",
                    }.get(task_type, "")
                    diagram = None
                    if task_type == "diagram_label":
                        output = BytesIO()
                        Image.new("RGB", (5, 5), color="white").save(output, format="PNG")
                        diagram = {"diagram_upload": SimpleUploadedFile("diagram.png", output.getvalue(), content_type="image/png")}
                    task = self.save_node("task", {
                        "title": task_type, "task_type": task_type, "display_variant": variant,
                        "passage": passage.pk, "instructions": "Bir yanıt verin.",
                        "body": "<p>Şekil veya tablo</p>", "order": index,
                        "max_selections_per_item": 2 if task_type == "multiple_choice" else 1,
                        "max_words_per_answer": 2, "allow_review_flag": "on", "allow_option_reuse": "on",
                        "diagram_alt": "Şehir haritası" if diagram else "",
                    }, section=section, files=diagram)
                    item = self.save_node("item", {
                        "prompt": f"{task_type} sorusu", "short_label": str(index + 1), "points": 1, "order": 0,
                    }, section=section, parent=task)
                    if task.expects_item_options:
                        choices = [self.save_node("option", {
                            "text": text, "order": n, "is_correct": correct,
                        }, section=section, parent=item) for n, (text, correct) in enumerate((
                            ("İstanbul", True), ("Ankara", task_type == "multiple_choice"), ("İzmir", False),
                        ))]
                        answer = {"option_ids": [choices[0].pk, choices[1].pk]} if task_type == "multiple_choice" else {"option_id": choices[0].pk}
                    elif task.uses_shared_options:
                        keys = {
                            "matching": ("a", "b"),
                            "true_false_not_given": ("true", "false", "not given"),
                            "yes_no_not_given": ("yes", "no", "not given"),
                        }[task_type]
                        choices = [self.save_node("shared_option", {
                            "option_key": value, "label": value.upper(), "text": value, "order": n,
                        }, section=section, parent=task) for n, value in enumerate(keys)]
                        self.save_node("answer", {"value": keys[0], "order": 0}, section=section, parent=item)
                        answer = {"option_id": choices[0].pk}
                    else:
                        self.save_node("answer", {"value": "AKILLI-TEST-KEY", "order": 0}, section=section, parent=item)
                        answer = {"text_answer": "AKILLI-TEST-KEY"}
                    performances.append((item, answer))

        self.assertEqual(exam_readiness_errors(self.draft), [])
        self.client.force_login(self.teacher)
        preview = self.client.get(self.url + "?view=preview")
        for task_type, _ in ReadingTask.TASK_TYPES:
            self.assertContains(preview, f"{task_type} sorusu", count=2)
        self.assertNotContains(preview, "AKILLI-TEST-KEY")
        self.assertContains(preview, 'alt="Şehir haritası"', count=2)
        self.assertContains(preview, "<strong>A.</strong>", count=2)
        self.assertFalse(ExamAttempt.objects.exists())
        listening = self.draft.sections.get(section_type="listening")
        audio_url = reverse("exam_listening_audio", args=[self.course.pk, self.draft.pk, listening.pk])
        diagram = listening.reading_tasks.get(task_type="diagram_label")
        diagram_url = reverse("exam_diagram_image", args=[self.course.pk, self.draft.pk, diagram.pk])
        playback = self.client.get(audio_url)
        self.assertEqual(playback.status_code, 200)
        self.assertEqual(b"".join(playback.streaming_content), listening_bytes)
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(audio_url).status_code, 404)
        self.assertEqual(self.client.get(diagram_url).status_code, 404)
        publish_exam(
            actor=self.teacher, course_id=self.course.pk, exam_id=self.draft.pk, confirmed=True,
            expected_revision=exam_revision(self.teacher, self.course, self.draft),
        )
        self.draft.refresh_from_db()
        self.assertEqual(self.client.get(audio_url).status_code, 404)
        attempt, created = start_exam_attempt(student=self.student, exam=self.draft)
        self.assertTrue(created)
        response = self.client.get(audio_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "audio/wav")
        self.assertIn("no-store", response["Cache-Control"])
        self.assertEqual(b"".join(response.streaming_content), listening_bytes)
        image = self.client.get(diagram_url)
        self.assertEqual(image.status_code, 200)
        self.assertEqual(image["Content-Type"], "image/png")
        self.assertTrue(b"".join(image.streaming_content).startswith(b"\x89PNG\r\n\x1a\n"))
        state_url = reverse("api_exam_section_state", args=[self.course.pk, self.draft.pk, listening.pk])
        state = self.client.get(state_url)
        self.assertContains(state, diagram_url)
        self.assertNotContains(state, "AKILLI-TEST-KEY")
        set_flag("frontend_v1_exam_attempt", enabled=True, reason="Live learner projection coverage")
        response = self.client.get(reverse("exam_detail", args=[self.course.pk, self.draft.pk]))
        self.assertContains(response, "structured_gap_fill sorusu")
        self.assertNotContains(response, "AKILLI-TEST-KEY")
        for item, answer in performances:
            with self.subTest(task=item.task.task_type, section=item.task.section.section_type):
                self.assertEqual(save_reading_response(attempt=attempt, item=item, payload=answer).awarded_score, 1)
        attempt.submit_for_review()
        attempt.finalize_review(self.teacher)
        self.assertEqual(attempt.score, 100)

    def test_child_scope_validation_and_failed_post_preserve_draft(self):
        first = self.save_node("section", {
            "section_type": "reading", "title": "First", "instructions": "Read", "max_score": 3,
            "time_limit_minutes": 20, "order": 0, "audio_play_limit": 0,
        })
        second = self.save_node("section", {
            "section_type": "listening", "title": "Second", "instructions": "Listen", "max_score": 3,
            "time_limit_minutes": 20, "order": 1, "audio_play_limit": 0,
        })
        passage = self.save_node("passage", {"title": "Other", "body": "<p>Passage</p>", "order": 0}, section=first)
        self.client.force_login(self.teacher)
        self.assertEqual(self.client.get(self.editor("passage", section=second.pk, row=passage.pk)).status_code, 404)
        self.assertEqual(self.client.get(self.editor("passage", section=self.section.pk)).status_code, 404)
        token = exam_revision(self.teacher, self.course, self.draft)
        response = self.client.post(self.editor("task", section=second.pk), {
            "action": "save", "editor_revision": token, "title": "Kiritilgan sarlavha",
            "task_type": "matching", "passage": passage.pk, "order": 0, "max_selections_per_item": 1,
            "max_words_per_answer": 0,
        })
        self.assertContains(response, "Kiritilgan sarlavha", status_code=400)
        self.assertFalse(ReadingTask.objects.exists())
        moved = self.client.post(self.editor("section", row=second.pk), {"action": "up", "editor_revision": token})
        self.assertEqual(moved.status_code, 302)
        self.assertEqual(list(self.draft.sections.values_list("pk", flat=True)), [second.pk, first.pk])
        replay = self.client.post(self.editor("section", row=first.pk), {"action": "up", "editor_revision": token})
        self.assertEqual(replay.status_code, 409)
        self.assertEqual(ReadingPassage.objects.count(), 1)
        self.assertFalse(ReadingItem.objects.exists())
        self.assertFalse(ReadingOption.objects.exists())

    def test_matching_reuse_setting_is_enforced_on_new_publications(self):
        self.exam.published_at = timezone.now()
        self.exam.save(update_fields=["published_at"])
        section = ExamSection.objects.create(
            exam=self.exam, title="O‘qish", section_type="reading", instructions="O‘qing", max_score=2,
        )
        task = ReadingTask.objects.create(section=section, task_type="matching", allow_option_reuse=False)
        option = ReadingOption.objects.create(task=task, text="Turkiya", option_key="a")
        first = ReadingItem.objects.create(task=task, prompt="Birinchi")
        second = ReadingItem.objects.create(task=task, prompt="Ikkinchi")
        attempt, _ = start_exam_attempt(student=self.student, exam=self.exam)
        save_reading_response(attempt=attempt, item=first, payload={"option_id": option.pk})
        with self.assertRaisesMessage(ValidationError, "boshqa savolda"):
            save_reading_response(attempt=attempt, item=second, payload={"option_id": option.pk})
        self.assertFalse(attempt.reading_responses.filter(item=second).exists())

    def test_grammar_writing_and_speaking_use_existing_learner_writers(self):
        questions = {}
        for order, kind in enumerate(("grammar_quiz", "writing", "speaking")):
            section = self.save_node("section", {
                "section_type": kind, "title": kind, "instructions": "Savolga javob bering.",
                "max_score": 10, "time_limit_minutes": 20, "order": order, "audio_play_limit": 0,
            })
            questions[kind] = self.save_node("question", {
                "text": f"{kind} savoli", "points": 10, "min_word_count": 1, "max_word_count": 20,
            }, section=section)
        grammar = questions["grammar_quiz"]
        self.assertTrue(any("variant kerak" in error for error in exam_readiness_errors(self.draft)))
        correct = self.save_node("choice", {"text": "Doğru", "is_correct": True}, section=grammar.exam_section, parent=grammar)
        self.save_node("choice", {"text": "Yanlış"}, section=grammar.exam_section, parent=grammar)
        self.client.force_login(self.teacher)
        preview = self.client.get(self.url + "?view=preview")
        self.assertContains(preview, "writing savoli")
        self.assertContains(preview, "speaking savoli")
        self.assertContains(preview, "grammar_quiz savoli")
        self.assertFalse(ExamAttempt.objects.exists())
        publish_exam(
            actor=self.teacher, course_id=self.course.pk, exam_id=self.draft.pk, confirmed=True,
            expected_revision=exam_revision(self.teacher, self.course, self.draft),
        )
        self.draft.refresh_from_db()
        attempt, _ = start_exam_attempt(student=self.student, exam=self.draft)
        result = save_question_answer(attempt=attempt, question=grammar, payload={"choice_id": correct.pk})
        self.assertEqual(result.awarded_score, 10)
        writing = save_question_answer(
            attempt=attempt, question=questions["writing"], payload={"answer_text": "Merhaba Dünya."},
        )
        self.assertEqual(writing.answer_text, "Merhaba Dünya.")
        audio = save_exam_audio(
            attempt=attempt, question=questions["speaking"],
            upload=SimpleUploadedFile("speaking.wav", b"RIFF\x10\x00\x00\x00WAVEfmt " + b"\x00" * 32),
        )
        self.assertTrue(audio.audio_key)
        attempt.submit_for_review()
        self.assertTrue(attempt.is_completed)
        self.assertFalse(attempt.is_reviewed)
