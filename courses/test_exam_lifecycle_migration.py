from django.contrib.auth import get_user_model
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase


class ExamLifecycleMigrationTests(TransactionTestCase):
    def test_existing_exam_and_result_keep_their_ids_and_new_exam_defaults_to_draft(self):
        previous = ("courses", "0027_certificate_public_verifier")
        current = ("courses", "0030_exam_diagram_image")
        student = get_user_model().objects.create_user(
            username="exam-migration-student", email="migration@example.test",
        )
        executor = MigrationExecutor(connection)
        self.addCleanup(lambda: MigrationExecutor(connection).migrate([current]))
        executor.migrate([previous])
        old = executor.loader.project_state([previous]).apps
        Course = old.get_model("courses", "Course")
        Exam = old.get_model("courses", "Exam")
        ExamAttempt = old.get_model("courses", "ExamAttempt")
        Certificate = old.get_model("courses", "Certificate")
        course = Course.objects.create(title="Eski kurs")
        exam = Exam.objects.create(course_id=course.pk, title="Eski imtihon", exam_type="final", weight_percentage=100)
        attempt = ExamAttempt.objects.create(
            exam_id=exam.pk, student_id=student.pk, score=87, is_completed=True, is_reviewed=True, passed=True,
        )
        certificate = Certificate.objects.create(
            course_id=course.pk, student_id=student.pk, certificate_id="EXAM-MIGRATION", final_score=87,
        )

        executor = MigrationExecutor(connection)
        executor.migrate([current])
        new = executor.loader.project_state([current]).apps
        Exam = new.get_model("courses", "Exam")
        self.assertEqual(Exam.objects.get(pk=exam.pk).publication_status, "published")
        self.assertEqual(new.get_model("courses", "ExamAttempt").objects.get(pk=attempt.pk).score, 87)
        self.assertEqual(new.get_model("courses", "Certificate").objects.get(pk=certificate.pk).final_score, 87)
        draft = Exam.objects.create(course_id=course.pk, title="Qoralama", exam_type="visa", weight_percentage=40)
        self.assertEqual(draft.publication_status, "draft")
