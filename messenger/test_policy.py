from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from cohorts.models import Cohort, Enrollment
from courses.models import Course
from .access import user_can_access_room
from .models import ChatRoom, Message
from .policy import visible_messages
from .views import _build_messenger_rooms


class PolicyTests(TestCase):
    def setUp(self):
        self.student, self.teacher, self.next = [
            get_user_model().objects.create_user(f"actor{i}", email=f"actor{i}@example.test", is_staff=bool(i))
            for i in range(3)
        ]
        self.course, self.enrollment = self.enroll("A")
        self.room = ChatRoom.objects.get(course=self.course, kind="academic_direct")

    def enroll(self, title):
        course = Course.objects.create(instructor=self.teacher, title=title, level="beginner")
        cohort = Cohort.objects.create(course=course, name=title, start_date=timezone.localdate())
        return course, Enrollment.objects.create(student=self.student, cohort=cohort, status="active")

    def test_course_separation_and_handoff(self):
        other, _ = self.enroll("B")
        self.assertEqual(ChatRoom.objects.filter(kind="academic_direct", learner=self.student).count(), 2)
        Message.objects.create(room=self.room, sender=self.student, text="Previous")
        self.course.instructor = self.next
        self.course.save(update_fields=["instructor"])
        self.room.refresh_from_db()
        self.assertFalse(user_can_access_room(self.teacher, self.room))
        self.assertTrue(user_can_access_room(self.next, self.room))
        self.assertFalse(visible_messages(self.room, self.next).exists())
        self.assertTrue(user_can_access_room(self.teacher, ChatRoom.objects.get(course=other, kind="academic_direct")))

    def test_rejoin_filters_gap_and_preview(self):
        for status in ["frozen", "active"]:
            self.enrollment.status = status
            self.enrollment.save()
            if status == "frozen":
                Message.objects.create(room=self.room, sender=self.teacher, text="Gap")
                self.assertFalse(user_can_access_room(self.student, self.room))
        room = _build_messenger_rooms(self.student)["tutor_room"]
        self.assertEqual(room.pk, self.room.pk)
        self.assertFalse(room.last_message_text)
        self.assertEqual(room.unread_count, 0)
        Message.objects.create(room=self.room, sender=self.teacher, text="New")
        self.assertEqual(list(visible_messages(room, self.student).values_list("text", flat=True)), ["New"])

    def test_reconcile_instructor_even_with_no_active_student(self):
        from django.core.management import call_command
        from io import StringIO

        self.enrollment.status = "frozen"
        self.enrollment.save()
        Course.objects.filter(pk=self.course.pk).update(instructor=self.next)
        group = ChatRoom.objects.get(cohort=self.enrollment.cohort)
        for _ in range(2):
            call_command("sync_messenger_access", "--apply", "--courses", stdout=StringIO())
        self.assertEqual(list(group.participants.all()), [self.next])
        self.assertEqual(group.memberships.get(user=self.next).tenures.count(), 1)

    def test_shared_and_stale_prompts_cannot_start_provider_work(self):
        from unittest.mock import patch
        from .tasks import generate_ai_response
        group = ChatRoom.objects.get(course=self.course, kind="academic_group")
        ai = ChatRoom.objects.get(learner=self.student, kind="ai_private")
        prompt = Message.objects.create(room=ai, sender=self.student, text="Draft", is_deleted=True)
        with patch("messenger.tasks.AIEngine.generate_reply") as provider, patch("aicontrol.supply.reserve_supply") as reserve:
            for room in (group, ai, self.room):
                self.assertIsNone(generate_ai_response.run(room.pk, self.student.pk, "secret", user_message_id=prompt.pk))
            ai.participants.add(self.next)
            self.assertIsNone(generate_ai_response.run(ai.pk, self.student.pk, "secret"))
            reserve.assert_not_called()
            provider.assert_not_called()


class RuntimeTests(TestCase):
    def test_role_leases_schema_gate_and_health(self):
        import uuid
        from unittest.mock import patch
        from .models import MessengerRuntimeInstanceLease
        from .runtime import heartbeat, ready, role_for, Incompatible

        self.assertEqual(role_for(["daphne", "-b"]), "web")
        self.assertEqual(role_for(["celery", "-A", "core", "worker"]), "worker")
        self.assertIsNone(role_for(["python", "manage.py", "migrate"]))
        first = uuid.uuid4()
        heartbeat("web", first)
        heartbeat("web", first)
        heartbeat("web", uuid.uuid4())
        self.assertEqual(MessengerRuntimeInstanceLease.objects.filter(role="web").count(), 2)
        with patch("messenger.runtime.manifest", side_effect=Incompatible):
            self.assertFalse(ready())
            self.assertEqual(self.client.get("/healthz").status_code, 200)
            self.assertEqual(self.client.get("/readyz").status_code, 503)
            with self.assertRaises(Incompatible):
                heartbeat("web", first)

    def test_production_requires_matching_image_and_release(self):
        import os
        from unittest.mock import patch
        from .runtime import verify_release, Incompatible

        with self.settings(IS_LOCAL=False), patch.dict(os.environ, {"SOURCE_VERSION": "a"*40,
                                                                   "AZURELMS_IMAGE_REVISION": "b"*40}):
            with self.assertRaises(Incompatible):
                verify_release()
            os.environ["AZURELMS_IMAGE_REVISION"] = "a"*40
            self.assertEqual(verify_release(), "a"*40)

    def test_unmatched_mode_or_unsupported_epoch_denies_admission(self):
        from .models import MessengerCutoverReceipt, MessengerEventTransportRoute
        from .runtime import ready
        route, _ = MessengerEventTransportRoute.objects.get_or_create(pk=1)
        route.mode = "v2"
        route.generation = 2
        route.save()
        self.assertFalse(ready())
        receipt = MessengerCutoverReceipt.objects.create(
            generation=2, mode="v2", min_membership_epoch=100, min_schema_epoch=2, min_event_epoch=1,
            min_writer_epoch=1, manifest_hash="test", release_sha="test", rooms=0, messages=0,
        )
        self.assertFalse(ready())
        with self.assertRaises(ValueError):
            receipt.save()
