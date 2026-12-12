import uuid
from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management.base import CommandError
from django.test import TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .delivery import claim, fanout, finish, pump
from .management.commands.messenger_transport import Command
from .models import (
    ChatEventDelivery, ChatEventOutbox, ChatRoom, MessengerEventTransportRoute, MessengerUserEvent,
    MessengerUserStream, MessengerCutoverReceipt,
)
from .runtime import heartbeat
from .writer import send_message, Rejected


class RecoveryTests(TestCase):
    def setUp(self):
        self.user, self.peer = [get_user_model().objects.create_user(
            f"test{n}", is_staff=True, email=f"tester{n}@example.test",
        ) for n in range(2)]
        self.room = ChatRoom.objects.create(room_type="private")
        self.room.participants.add(self.user, self.peer)
        self.client.force_login(self.user)
        self.history = reverse("messenger:get_room_messages", args=[self.room.pk])
        self.inbox = reverse("messenger:inbox_snapshot")
        self.route, _ = MessengerEventTransportRoute.objects.get_or_create(pk=1)
        self.enterContext(patch("core.realtime_limits.mutation_delay", return_value=0))

    def activate(self):
        self.route.mode = "v2"
        self.route.generation = 2
        self.route.save()
        MessengerCutoverReceipt.objects.create(
            generation=2, mode="v2", min_membership_epoch=1, min_schema_epoch=2,
            min_event_epoch=1, min_writer_epoch=1, manifest_hash="test", release_sha="test", rooms=0, messages=0,
        )

    def send(self, nonce="send-1"):
        return send_message(user_id=self.user.pk, room_id=self.room.pk, nonce=nonce, text="private").message

    def test_recovery_after_edit_delete_and_snapshot_fences(self):
        msg = self.send()
        snapshot = self.client.get(self.history).json()
        self.assertEqual((snapshot["snapshot_event_cursor"], snapshot["snapshot_message_sequence"]), (1, 1))
        for operation in ("edit_message", "delete_message"):
            url = reverse("messenger:" + operation, args=[msg.pk])
            result = self.client.post(url, {"text": "replacement"}, content_type="application/json")
            self.assertEqual(result.status_code, 200)
        delta = self.client.get(self.history, {"after_event_cursor": "1"}).json()
        self.assertEqual(delta["scanned_through_event_cursor"], 3)
        self.assertEqual(len(delta["messages"]), 2)
        self.assertTrue(all(row["is_deleted"] and row["version"] == 3 for row in delta["messages"]))
        self.assertNotIn("replacement", str(delta))
        self.assertEqual(self.client.get(self.history, {"after_event_cursor": "4"}).status_code, 409)
        ChatRoom.objects.filter(pk=self.room.pk).update(event_retention_floor=2)
        self.assertEqual(self.client.get(self.history, {"after_event_cursor": "1"}).json()["code"],
                         "snapshot_required")
        self.assertEqual(self.client.get(self.history, {"after_sequence": "0"}).json()["messages"][0]["id"], msg.pk)
        self.assertEqual(self.client.get(self.history, {"around": 1}).status_code, 200)
        self.assertEqual(self.client.get(self.history, {"client_message_id": "send-1"}).json()["messages"][0]["id"],
                         msg.pk)
        self.client.force_login(self.peer)
        payload = self.client.get(self.history, {"after_event_cursor": "2"}).json()["messages"][0]
        self.assertFalse(payload["can_edit"])
        self.assertIsNone(payload["client_message_id"])
        self.assertEqual(self.client.get(self.history, {"client_message_id": "send-1"}).json()["messages"], [])
        self.room.participants.remove(self.peer)
        self.assertEqual(self.client.get(self.history, {"after_event_cursor": "2"}).status_code, 403)

    def test_paused_edits_and_unknown_events_do_not_advance(self):
        msg = self.send()
        self.route.admission_paused = True
        self.route.save()
        url = reverse("messenger:edit_message", args=[msg.pk])
        result = self.client.post(url, {"text": "changed"}, content_type="application/json")
        self.assertEqual(result.status_code, 503)
        msg.refresh_from_db()
        self.assertEqual((msg.version, msg.text), (1, "private"))
        self.room.events.update(event_type="unknown.critical")
        response = self.client.get(self.history, {"after_event_cursor": "0"})
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json(), {"status": "error", "code": "upgrade_required"})

    def test_lost_broker_ack_retries_one_logical_delivery(self):
        self.activate()
        self.send()
        self.assertTrue(pump(ChatEventOutbox))
        self.assertEqual(MessengerUserEvent.objects.count(), 2)
        self.assertEqual(ChatEventDelivery.objects.count(), 2)
        with patch("messenger.delivery.get_channel_layer", side_effect=RuntimeError("private")):
            self.assertTrue(pump(ChatEventDelivery))
        item = ChatEventDelivery.objects.get(attempt=1)
        self.assertEqual(item.safe_error, "transport_failed")
        self.assertEqual(item.status, "pending")
        ChatEventDelivery.objects.filter(pk=item.pk).update(available_at=timezone.now()-timedelta(minutes=1))
        with patch("messenger.delivery.async_to_sync") as send:
            self.assertTrue(pump(ChatEventDelivery))
            self.assertNotIn("private", str(send.return_value.call_args))
        item.refresh_from_db()
        self.assertEqual(item.status, "published")
        self.assertEqual(item.attempt, 2)
        self.assertEqual(self.client.get(self.inbox).json()["snapshot_user_event_cursor"], 1)
        self.assertTrue(self.client.get(self.inbox, {"after_user_event_cursor": 0}).json()["refresh"])
        MessengerUserStream.objects.filter(recipient=self.user).update(retention_floor=1)
        self.assertEqual(self.client.get(self.inbox, {"after_user_event_cursor": 0}).status_code, 409)

    def test_lease_expiry_stale_finish_and_repeated_fanout_do_not_duplicate(self):
        self.activate()
        self.send()
        old = claim(ChatEventOutbox)
        self.assertIsNone(claim(ChatEventOutbox))
        ChatEventOutbox.objects.update(lease_expires_at=timezone.now()-timedelta(seconds=1))
        fresh = claim(ChatEventOutbox)
        self.assertFalse(finish(old, "published"))
        self.room.participants.remove(self.peer)
        fanout(fresh)
        ChatEventOutbox.objects.update(status="pending")
        self.assertTrue(pump(ChatEventOutbox))
        self.assertEqual(MessengerUserEvent.objects.get().recipient_id, self.user.pk)
        self.assertEqual(ChatEventDelivery.objects.count(), 1)
        self.room.participants.remove(self.user)
        self.assertTrue(pump(ChatEventDelivery))
        self.assertEqual(ChatEventDelivery.objects.get().status, "suppressed")

    def test_only_clean_paused_routes_may_switch(self):
        self.send()
        self.assertIsNone(claim(ChatEventOutbox))
        control = Command()
        control.handle(action="pause")
        with self.assertRaises(Rejected):
            self.send("b")
        with self.assertRaises(CommandError):
            control.handle(action="v2")
        heartbeat("events", uuid.uuid4())
        with self.assertRaises(CommandError):
            control.handle(action="v2")
        self.assertFalse(MessengerCutoverReceipt.objects.exists())
        self.assertEqual(ChatEventOutbox.objects.get().status, "compatibility_only")
        control.handle(action="resume")

    def test_clean_cutover_and_rollback_do_not_publish_old_messages(self):
        from .policy import ai_draft
        self.room.delete()
        self.room = ai_draft(self.user, "Title")
        self.send()
        heartbeat("events", uuid.uuid4())
        control = Command()
        for action in ["pause", "v2", "resume"]:
            control.handle(action=action)
        self.assertIsNone(claim(ChatEventOutbox))
        self.send("new")
        self.assertTrue(pump(ChatEventOutbox))
        for action in ["pause", "compatibility", "resume"]:
            control.handle(action=action)
        self.assertIsNone(claim(ChatEventDelivery))
        self.assertEqual(MessengerCutoverReceipt.objects.count(), 2)
        from django.db import IntegrityError, transaction
        from .models import Message
        with self.assertRaises(IntegrityError), transaction.atomic():
            Message.objects.create(room=self.room, sender=self.user, text="bypassed")
        self.send("after-rollback")


class InboxSocketTests(TransactionTestCase):
    async def test_hint_is_recipient_only_and_revoked_session_closes(self):
        from channels.db import database_sync_to_async
        from channels.layers import get_channel_layer
        from channels.testing import WebsocketCommunicator
        from django.conf import settings
        from django.contrib.sessions.models import Session
        from django.test import Client
        from core.asgi import application

        @database_sync_to_async
        def credentials():
            accounts = []
            for n in range(2):
                user = get_user_model().objects.create_user(f"inbox{n}", email=f"inbox{n}@example.test")
                client = Client()
                client.force_login(user)
                accounts.append((user.pk, client.cookies[settings.SESSION_COOKIE_NAME].value))
            return accounts

        accounts = await credentials()
        sockets = [
            WebsocketCommunicator(application, "/ws/messenger/inbox/", headers=[
                (b"origin", b"http://localhost:8000"),
                (b"cookie", f"{settings.SESSION_COOKIE_NAME}={key}".encode()),
            ]) for _, key in accounts
        ]
        try:
            for socket in sockets:
                self.assertTrue((await socket.connect())[0])
            actor, key = accounts[0]
            layer = get_channel_layer()
            hint = {"type": "inbox_hint", "recipient_id": actor, "cursor": 1}
            await layer.group_send(f"inbox_{actor}", hint)
            self.assertEqual(await sockets[0].receive_json_from(), {"event_type": "inbox_changed", "cursor": 1})
            self.assertTrue(await sockets[1].receive_nothing(timeout=0.15))
            await Session.objects.filter(session_key=key).adelete()
            await layer.group_send(f"inbox_{actor}", hint)
            self.assertEqual((await sockets[0].receive_json_from())["type"], "access_revoked")
            self.assertEqual((await sockets[0].receive_output())["code"], 4403)
        finally:
            for socket in sockets:
                await socket.disconnect()
