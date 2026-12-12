from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from cohorts.models import Cohort, Enrollment
from courses.models import Course

from .models import ChatRoom, ChatRoomUserState, Message, MessengerUserEvent
from .writer import send_message


class WatermarkTests(TestCase):
    def setUp(self):
        self.user, self.teacher = [
            get_user_model().objects.create_user(f"reader{n}", email=f"r{n}@example.test", is_staff=bool(n))
            for n in range(2)
        ]
        course = Course.objects.create(title="Chat", level="beginner", instructor=self.teacher)
        cohort = Cohort.objects.create(name="Class", course=course, start_date=timezone.localdate())
        self.enrollment = Enrollment.objects.create(student=self.user, cohort=cohort, status="active")
        self.room = ChatRoom.objects.get(cohort=cohort)
        self.client.force_login(self.user)
        self.read = reverse("messenger:mark_room_read", args=[self.room.pk])
        self.enterContext(patch("core.realtime_limits.mutation_delay", return_value=0))

    def send(self, nonce, sender=None):
        return send_message(room_id=self.room.pk, user_id=(sender or self.teacher).pk,
                            text="Example", nonce=nonce).message

    def post(self, sequence):
        return self.client.post(self.read, {"through_sequence": sequence}, content_type="application/json")

    def count(self):
        for name in ("get_user_rooms", "inbox_snapshot"):
            data = self.client.get(reverse("messenger:" + name)).json()
            count = next(room["unread_count"] for room in data["rooms"] if room["id"] == self.room.pk)
            if name == "get_user_rooms":
                expected = count
            else:
                self.assertEqual(count, expected)
        return count

    def test_ties_old_state_and_devices(self):
        messages = Message.objects.bulk_create([
            Message(room=self.room, sender=self.teacher, text="equal") for _ in range(3)
        ])
        now = timezone.now()
        self.room.messages.update(created_at=now, is_read=True)
        ChatRoomUserState.objects.create(room=self.room, user=self.user, last_read_at=now)
        self.assertEqual(self.count(), 3)
        self.send("own", self.user)
        self.assertEqual(self.count(), 3)
        self.assertEqual(self.post(2).json()["unread_count"], 1)
        self.assertEqual(self.post(1).json()["last_read_sequence"], 2)
        self.assertEqual(self.post(5).status_code, 404)
        self.assertEqual(self.count(), 1)
        response = self.client.post(self.read, {"through_message_id": messages[2].pk}, content_type="application/json")
        self.assertEqual(response.json()["unread_count"], 0)
        self.assertEqual(self.count(), 0)

    def test_rejoin_cannot_ack_absent_period_and_counters_exclude_deleted(self):
        self.send("old")
        self.post(1)
        self.enrollment.status = "frozen"
        self.enrollment.save()
        self.send("gap")
        self.assertEqual(self.post(2).status_code, 404)
        self.enrollment.status = "active"
        self.enrollment.save()
        self.assertEqual(self.post(2).status_code, 404)
        self.assertEqual(self.count(), 0)
        msg = self.send("new")
        self.assertEqual(self.count(), 1)
        self.client.force_login(self.teacher)
        self.client.post(reverse("messenger:delete_message", args=[msg.pk]), {}, content_type="application/json")
        self.client.force_login(self.user)
        self.assertEqual(self.count(), 0)

    def test_reconcile_records_ambiguous_timestamp_without_writing(self):
        import json
        from io import StringIO
        from django.core.management import call_command

        message = self.send("one")
        ChatRoomUserState.objects.create(room=self.room, user=self.user, last_read_at=message.created_at)
        before = list(self.room.user_states.values())
        report = json.loads(call_command("reconcile_messenger_unread", stdout=StringIO()))
        self.assertEqual(report["counts"]["changed"], 1)
        self.assertEqual(report["reasons"]["equal_timestamp"], 1)
        self.assertNotEqual(report["legacy_sha256"], report["current_sha256"])
        self.assertEqual(before, list(self.room.user_states.values()))

    def test_numbered_history_uses_sequence_when_clock_order_changes(self):
        from datetime import timedelta
        first = self.send("first")
        last = self.send("second")
        Message.objects.filter(pk=last.pk).update(created_at=first.created_at - timedelta(seconds=2))
        url = reverse("messenger:get_room_messages", args=[self.room.pk])
        self.assertEqual([row["id"] for row in self.client.get(url).json()["messages"]], [first.pk, last.pk])
        self.assertEqual([row["id"] for row in self.client.get(url, {"before": last.pk}).json()["messages"]], [first.pk])
        self.assertEqual(self.post(1).json()["unread_count"], 1)

    def test_read_updates_only_own_stream_once(self):
        self.send("one")
        with patch("messenger.reads.generation", return_value=2):
            self.post(1)
            self.post(1)
        event = MessengerUserEvent.objects.get(event_type="read.changed")
        self.assertEqual(event.recipient_id, self.user.pk)
        self.assertEqual(self.room.events.count(), 1)


class ReadConcurrencyTests(TransactionTestCase):
    def test_late_ack_cannot_consume_parallel_send(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        from django.db import connection, connections
        from .reads import advance, unread_count
        from .policy import active_tenure

        if connection.vendor == "sqlite" and connection.creation.is_in_memory_db(connection.settings_dict["NAME"]):
            self.skipTest("requires file-based SQLite or PostgreSQL")
        reader, teacher = [
            get_user_model().objects.create_user(f"device{n}", email=f"d{n}@example.test", is_staff=bool(n))
            for n in range(2)
        ]
        course = Course.objects.create(title="Room", level="beginner", instructor=teacher)
        cohort = Cohort.objects.create(name="Class", course=course, start_date=timezone.localdate())
        Enrollment.objects.create(student=reader, cohort=cohort, status="active")
        room = ChatRoom.objects.get(cohort=cohort)
        gate = Barrier(3)

        def append(n):
            return send_message(user_id=teacher.pk, room_id=room.pk, text="Hello", nonce=str(n))

        def dispatch(n):
            try:
                gate.wait(timeout=20)
                if n == 3:
                    return append(n)
                return advance(reader, room.pk, sequence=n)
            finally:
                connections.close_all()

        with patch("core.realtime_limits.mutation_delay", return_value=0), ThreadPoolExecutor(max_workers=3) as pool:
            append(1)
            append(2)
            list(pool.map(dispatch, [1, 2, 3], timeout=60))
        room.refresh_from_db()
        self.assertEqual(active_tenure(room, reader).last_read_sequence, 2)
        self.assertEqual(unread_count(room, reader, room.user_states.get(user=reader)), 1)
