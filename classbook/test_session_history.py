import csv
import io

from django.test import TestCase
from django.urls import reverse

from bot.services import close_lesson_session, register_checkin
from cohorts.models import Attendance, Enrollment
from core.flags import set_flag
from courses.models import CohortLessonRelease

from .frontend_v1_live import session_revision
from .models import LessonPlaybook, PlaybookExercise
from .services import finish_class_session, open_activity, start_class_session, submit_response
from .tests import ClassbookFixtureMixin


class SessionHistoryTests(ClassbookFixtureMixin, TestCase):
    def test_history_is_reachable_from_teacher_home_in_each_layout(self):
        session = self.start()
        self.assertTrue(finish_class_session(actor=self.teacher, session=session).ok)
        report = reverse("classbook:teacher_session", args=[session.pk])
        home = reverse("classbook:teacher_home")
        for preparation, calm in ((False, False), (True, False), (True, True)):
            set_flag("frontend_v1_classbook_preparation", enabled=preparation, reason="History layout regression")
            set_flag("platform_calm_v1", enabled=calm, reason="History layout regression")
            self.client.force_login(self.teacher)
            self.assertContains(self.client.get(home), f'href="{report}">Dars hisobotini ochish')
            self.client.force_login(self.other_teacher)
            self.assertNotContains(self.client.get(home), report)
            self.assertEqual(self.client.get(report).status_code, 404)

    def test_resume_and_finish_use_the_started_plan_even_after_reordering_and_unpublishing(self):
        session = self.start()
        revision = session_revision(self.teacher, session)
        self.playbook.status = LessonPlaybook.STATUS_DRAFT
        self.playbook.auto_release_lesson = False
        self.playbook.announce_names = True
        self.playbook.homework_message = "Updated homework"
        self.playbook.save()
        self.step.order = 2
        self.step.save()
        PlaybookExercise.objects.create(playbook=self.playbook, exercise=self.exercise, order=3)

        resumed = start_class_session(actor=self.teacher, cohort=self.cohort, lesson=self.lesson)
        self.assertEqual(resumed.code, "already_open")
        self.assertEqual(resumed.session.pk, session.pk)
        self.assertEqual(list(session.classbook_activities.values_list("order", flat=True)), [1])
        self.assertEqual(session_revision(self.teacher, resumed.session), revision)

        closed = close_lesson_session(chat_id=self.cohort.telegram_chat_id, actor_telegram_id=self.teacher.telegram_id)
        self.assertTrue(closed.ok, closed.message)
        self.assertFalse(closed.announce_names)
        self.assertTrue(CohortLessonRelease.objects.get(cohort=self.cohort, lesson=self.lesson).is_released)
        homework = session.classbook_group_deliveries.get(external_key__endswith="-homework")
        self.assertIn("Tanishuv dialogini", homework.text)
        self.assertEqual(finish_class_session(actor=self.teacher, session=session).code, "already_closed")
        self.assertEqual(Attendance.objects.filter(lesson=self.lesson).count(), 3)

        self.playbook.status = LessonPlaybook.STATUS_READY
        self.playbook.save()
        next_session = self.start()
        self.assertEqual(list(next_session.classbook_activities.values_list("order", flat=True)), [2, 3])
        self.assertEqual(next_session.classbook_start["settings"]["homework_message"], "Updated homework")

    def test_history_keeps_accepted_participation_and_does_not_grant_access(self):
        session = self.start()
        register_checkin(session_id=session.pk, telegram_user_id=self.student.telegram_id)
        Enrollment.objects.filter(pk=self.enrollment.pk).update(status=Enrollment.STATUS_FROZEN)
        Enrollment.objects.filter(pk=self.absent_enrollment.pk).update(status=Enrollment.STATUS_FROZEN)
        newcomer = Enrollment.objects.create(
            student=self.outsider, cohort=self.cohort, status=Enrollment.STATUS_ACTIVE,
            next_payment_deadline=self.enrollment.next_payment_deadline,
        )
        activity = session.classbook_activities.get()
        open_activity(actor=self.teacher, activity=activity)
        self.assertEqual(submit_response(user=self.student, activity=activity, answer="o2").code, "no_access")
        self.assertTrue(submit_response(user=self.outsider, activity=activity, answer="o2").ok)
        self.assertTrue(finish_class_session(actor=self.teacher, session=session).ok)
        session.refresh_from_db()
        self.assertEqual(session.classbook_attendance["marks"], {
            str(self.enrollment.pk): Attendance.STATUS_PRESENT,
            str(newcomer.pk): Attendance.STATUS_PRESENT,
            str(self.second_enrollment.pk): Attendance.STATUS_ABSENT,
        })
        self.assertFalse(Attendance.objects.filter(lesson=self.lesson, enrollment=self.absent_enrollment).exists())
        Attendance.objects.filter(lesson=self.lesson, enrollment=self.enrollment).update(status=Attendance.STATUS_ABSENT)
        self.client.force_login(self.teacher)
        response = self.client.get(reverse("classbook:teacher_session_export", args=[session.pk]))
        rows = {row["Username"]: row for row in csv.DictReader(io.StringIO(response.content.decode("utf-8-sig")))}
        self.assertEqual(rows[self.student.username]["Davomat"], "Keldi")
        self.assertEqual(rows[self.outsider.username]["Dars boshidagi ro‘yxat"], "Yo‘q")
        self.assertEqual(rows[self.absent.username]["Davomat"], "Belgilanmagan")
        enrollment_id = self.enrollment.pk
        self.enrollment.delete()
        response = self.client.get(reverse("classbook:teacher_session_export", args=[session.pk]))
        self.assertContains(response, "A’zolik topilmadi")
        self.assertNotContains(response, "student@classbook.test")
        self.assertIn(str(enrollment_id), session.classbook_attendance["checkins"])
