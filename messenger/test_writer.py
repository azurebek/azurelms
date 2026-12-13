import uuid
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, TransactionTestCase, override_settings

from core import realtime_limits
from .models import (ChatEventOutbox, ChatOperationReceipt, ChatRoom, ChatRoomUserState, Message,
                     MessengerActorSubject, MessengerEventTransportRoute)
from .writer import Rejected, bridge, send_message, send_service_message


class WriterTests(TestCase):
    def setUp(self):
        self.actor = get_user_model().objects.create_user("writer", email="writer@example.test", is_staff=True)
        self.room = ChatRoom.objects.create(room_type="private")
        self.room.participants.add(self.actor)
        self.route, _ = MessengerEventTransportRoute.objects.get_or_create(pk=1)
        self.keys = {"user_id": self.actor.pk, "room_id": self.room.pk, "nonce": "1701-ab", "text": " e\u0301\r\nx "}
        key = f"realtime:v1:changes:{self.actor.pk}:{self.room.pk}"
        cache.delete(key)
        self.addCleanup(cache.delete, key)

    def test_replay_cross_transport_nfc_no_duplicate_effects_no_read(self):
        accepted = send_message(**self.keys)
        self.assertFalse(accepted.replay)
        self.assertEqual(accepted.message.text, "é\nx")
        operation = bridge(self.actor.pk, self.room.public_id, self.keys["nonce"])
        with patch("core.realtime_limits.mutation_delay") as budget:
            replay = send_message(**(self.keys | {"operation_id": operation, "text": "é\nx"}))
            budget.assert_not_called()
        self.assertTrue(replay.replay)
        self.assertEqual(replay.message.pk, accepted.message.pk)
        self.assertEqual(Message.objects.count(), 1)
        self.assertEqual(ChatOperationReceipt.objects.count(), 1)
        self.assertEqual(ChatEventOutbox.objects.count(), 1)
        self.assertFalse(ChatRoomUserState.objects.exists())
        self.room.refresh_from_db()
        self.assertEqual((self.room.next_event_cursor, self.room.next_sequence), (2, 2))

    def test_conflicts_preserve_accepted_result_and_nonce_is_room_scoped(self):
        operation = uuid.uuid4()
        keys = self.keys | {"operation_id": operation}
        original = send_message(**keys)
        occupied = uuid.uuid4()
        for altered in ({"text": "different"}, {"operation_id": occupied}, {"nonce": "new"},
                        {"nonce": "fresh", "operation_id": occupied},
                        {"skill": "grammar_corrector"}):
            with self.assertRaisesRegex(Rejected, "idempotency_conflict"):
                send_message(**(keys | altered))
        self.assertEqual(ChatOperationReceipt.objects.get(operation_id=operation).result_id, original.message.public_id)
        self.assertEqual(ChatOperationReceipt.objects.get(operation_id=occupied).status, "rejected")
        self.assertEqual(ChatOperationReceipt.objects.count(), 2)
        self.assertEqual(Message.objects.count(), 1)
        other = ChatRoom.objects.create(room_type="private")
        other.participants.add(self.actor)
        self.assertFalse(send_message(**(self.keys | {"room_id": other.pk})).replay)

    def test_unattributed_legacy_message_needs_review_before_conversion(self):
        from messenger.baseline import prepare_locked
        from messenger.history import HistoryConflict

        self.room.kind = "support"
        row = Message.objects.create(room=self.room, text="ambiguous")
        with self.assertRaisesRegex(HistoryConflict, "ambiguous_legacy_actor"):
            prepare_locked(self.room)
        row.refresh_from_db()
        self.assertIsNone(row.sequence)
        self.assertFalse(ChatOperationReceipt.objects.exists())

    def test_service_identity_deduplicates_without_synthetic_user(self):
        args = dict(room_id=self.room.pk, scope="test.notice", key="key-1", text="Notice")
        result = send_service_message(**args)
        self.assertTrue(send_service_message(**args).replay)
        self.assertIsNone(result.message.sender_id)
        self.assertEqual(MessengerActorSubject.objects.count(), 0)

    def test_revoked_replay_cannot_read_prior_result(self):
        send_message(**self.keys)
        self.room.participants.remove(self.actor)
        with self.assertRaisesRegex(Rejected, "access_revoked"):
            send_message(**self.keys)

    def test_temporary_failure_and_outbox_failure_leave_no_receipt(self):
        with patch("core.realtime_limits.mutation_delay", side_effect=realtime_limits.Unavailable):
            with self.assertRaisesRegex(Rejected, "temporary_transport_failure"):
                send_message(**self.keys)
        with patch("core.realtime_limits.mutation_delay", return_value=1550):
            with self.assertRaisesRegex(Rejected, "rate_limited"):
                send_message(**self.keys)
        with patch("messenger.writer.append_event", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                send_message(**self.keys)
        self.assertFalse(ChatOperationReceipt.objects.exists())
        self.assertFalse(Message.objects.exists())
        self.assertEqual(send_message(**self.keys).message.sequence, 1)

    def test_key_rotation_and_compacted_fingerprint_remain_terminal(self):
        with override_settings(SECRET_KEY="test-key-a"):
            send_message(**self.keys)
        with override_settings(SECRET_KEY="test-key-b", SECRET_KEY_FALLBACKS=["test-key-a"]):
            self.assertTrue(send_message(**self.keys).replay)
        with override_settings(SECRET_KEY="test-key-c", SECRET_KEY_FALLBACKS=[]):
            with self.assertRaisesRegex(Rejected, "idempotency_key_expired"):
                send_message(**self.keys)


class ConcurrentWriterTests(TransactionTestCase):
    def test_parallel_retries_get_same_record_without_counter_gap(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        from django.db import connection, connections

        if connection.vendor == "sqlite" and connection.creation.is_in_memory_db(connection.settings_dict["NAME"]):
            self.skipTest("requires file-based SQLite or PostgreSQL")
        user = get_user_model().objects.create_user("race", email="race@example.test", is_staff=True)
        room = ChatRoom.objects.create(room_type="private")
        room.participants.add(user)
        MessengerEventTransportRoute.objects.get_or_create(pk=1)
        gate = Barrier(20)

        def submit():
            try:
                gate.wait(timeout=10)
                saved = send_message(user_id=user.pk, room_id=room.pk, nonce="race1", text="Test")
                return saved.message.pk, saved.replay
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=20) as pool:
            jobs = [pool.submit(submit) for _ in range(20)]
            results = [job.result(timeout=60) for job in jobs]
        self.assertEqual(len({key for key, replay in results}), 1)
        self.assertEqual(sum(replay for key, replay in results), 19)
        self.assertEqual(Message.objects.filter(room=room).count(), 1)
        self.assertEqual(ChatEventOutbox.objects.filter(room=room).count(), 1)
        self.assertEqual(ChatOperationReceipt.objects.filter(room=room).count(), 1)
        room.refresh_from_db()
        self.assertEqual((room.next_sequence, room.next_event_cursor), (2, 2))


    def test_parallel_distinct_messages_get_gapless_sequences(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        from django.db import connection, connections

        if connection.vendor == "sqlite" and connection.creation.is_in_memory_db(connection.settings_dict["NAME"]):
            self.skipTest("requires file-based SQLite or PostgreSQL")
        user = get_user_model().objects.create_user("racer", email="racer@example.test", is_staff=True)
        room = ChatRoom.objects.create(room_type="private")
        room.participants.add(user)
        MessengerEventTransportRoute.objects.get_or_create(pk=1)
        gate = Barrier(20)

        def submit(index):
            try:
                gate.wait(timeout=20)
                saved = send_message(user_id=user.pk, room_id=room.pk, nonce=str(index), text=f"Test {index}")
                return saved.message.sequence
            finally:
                connections.close_all()

        with patch("core.realtime_limits.mutation_delay", return_value=0), ThreadPoolExecutor(max_workers=20) as pool:
            jobs = [pool.submit(submit, index) for index in range(20)]
            sequences = [job.result(timeout=60) for job in jobs]
        self.assertEqual(sorted(sequences), list(range(1, 21)))
        self.assertEqual(ChatEventOutbox.objects.filter(room=room).count(), 20)
        self.assertEqual(ChatOperationReceipt.objects.filter(room=room).count(), 20)
