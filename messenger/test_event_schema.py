import uuid

from django.contrib.auth import get_user_model
from django.db import IntegrityError, connection, transaction
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from .history import HistoryConflict, baseline_locked
from .models import (
    ChatEventDelivery, ChatEventOutbox, ChatOperationReceipt, ChatRoom, Message, MessengerActorSubject,
    MessengerEventTransportRoute, MessengerUserEvent,
)


class EventSchemaTests(TestCase):
    def setUp(self):
        self.room = ChatRoom.objects.create(room_type="ai")
        self.actor = get_user_model().objects.create_user("example", email="x@example.test")

    def test_equal_time_legacy_body_independent_no_fake_receipts(self):
        rows = [Message(room=self.room, text="secret", **values) for values in (
            {"sender": self.actor}, {"is_ai_response": True}, {}, {"attachment": "secret.png"},
        )]
        Message.objects.bulk_create(rows)
        Message.objects.update(created_at=timezone.now(), public_id=None)
        preview = baseline_locked(self.room)
        self.assertEqual(preview["missing"], 4)
        self.assertFalse(Message.objects.exclude(sequence=None).exists())
        self.assertEqual(preview, baseline_locked(self.room, apply=True))
        self.assertEqual(baseline_locked(self.room, apply=True), dict(preview, missing=0))
        self.assertFalse(ChatOperationReceipt.objects.exists())
        self.assertFalse(ChatEventOutbox.objects.exists())
        self.assertEqual(self.room.next_sequence, 5)
        self.assertEqual(self.room.last_message_id, rows[-1].pk)
        self.assertEqual(list(Message.objects.order_by("sequence").values_list("kind", flat=True)),
                         ["text", "ai", "system", "attachment"])
        for row in Message.objects.all():
            self.assertEqual(row.client_message_id, f"legacy:{row.public_id}")
            self.assertIsNone(row.operation_receipt_id)
        Message.objects.filter(pk=rows[0].pk).update(client_payload_hash="bad")
        with self.assertRaises(HistoryConflict):
            baseline_locked(self.room, apply=True)

    def test_actor_unlink_never_reuses_subject(self):
        ref = MessengerActorSubject.objects.create(user=self.actor)
        self.actor.delete()
        ref.refresh_from_db()
        self.assertEqual(ref.state, "pseudonymized")
        self.assertIsNone(ref.user)
        user = get_user_model().objects.create_user("example", email="x@example.test")
        self.assertNotEqual(MessengerActorSubject.objects.create(user=user).opaque_ref, ref.opaque_ref)

    def test_body_free_event_refs_and_unique_cursors(self):
        route, _ = MessengerEventTransportRoute.objects.get_or_create(pk=1)
        self.assertEqual(route.mode, "compatibility")
        event = dict(room=self.room, event_cursor=1, version=1, event_type="room.changed",
                     transport_generation=route.generation)
        row = ChatEventOutbox.objects.create(event_id=uuid.uuid4(), **event)
        with self.assertRaises(IntegrityError), transaction.atomic():
            ChatEventOutbox.objects.create(event_id=uuid.uuid4(), **event)
        values = dict(recipient=self.actor, user_event_cursor=1, room=self.room, room_event=row,
                      event_type="room.changed")
        user_event = MessengerUserEvent.objects.create(logical_key="one", **values)
        with self.assertRaises(IntegrityError), transaction.atomic():
            MessengerUserEvent.objects.create(logical_key="two", **values)
        delivery = dict(recipient=self.actor, user_event=user_event, transport_generation=1)
        ChatEventDelivery.objects.create(delivery_key="one", **delivery)
        with self.assertRaises(IntegrityError), transaction.atomic():
            ChatEventDelivery.objects.create(delivery_key="two", **delivery)
        for model in [ChatEventDelivery, ChatEventOutbox, MessengerUserEvent, ChatOperationReceipt]:
            self.assertFalse({"text", "body", "attachment", "payload", "username"} &
                             {f.name for f in model._meta.fields})



class UpgradeTests(TransactionTestCase):
    def test_old_messages_unclaimed_and_retained(self):
        from django.db.migrations.executor import MigrationExecutor
        previous = ("messenger", "0016_membership_expand")
        current = ("messenger", "0017_event_expand")
        executor = MigrationExecutor(connection)
        self.addCleanup(lambda: MigrationExecutor(connection).migrate(executor.loader.graph.leaf_nodes()))
        executor.migrate([previous])
        apps = executor.loader.project_state([previous]).apps
        room = apps.get_model("messenger", "ChatRoom").objects.create(room_type="ai")
        old = apps.get_model("messenger", "Message")
        old.objects.bulk_create([old(room=room, text="a", is_ai_response=True),
                                 old(room=room, text="", attachment="private.pdf")])
        MigrationExecutor(connection).migrate([current])
        apps = executor.loader.project_state([current]).apps
        rows = apps.get_model("messenger", "Message").objects.filter(room_id=room.pk)
        self.assertEqual(rows.filter(sequence=None, public_id=None, operation_receipt=None).count(), 2)
        self.assertTrue(rows.filter(attachment="private.pdf").exists())
        self.assertEqual(apps.get_model("messenger", "MessengerEventTransportRoute").objects.get(pk=1).mode,
                         "compatibility")
        rows.filter(is_ai_response=True).update(public_id=uuid.uuid4())
        with self.assertRaisesRegex(RuntimeError, "Keep Messenger"):
            MigrationExecutor(connection).migrate([previous])
