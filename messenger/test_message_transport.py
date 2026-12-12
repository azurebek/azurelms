import tempfile
import uuid
from unittest.mock import patch

from channels.testing import WebsocketCommunicator
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import Client, TransactionTestCase
from django.urls import reverse

from core.asgi import application
from core.socket_testing import socket_headers
from .models import ChatEventOutbox, ChatOperationReceipt, ChatRoom, Message


class SendTransportTests(TransactionTestCase):
    def setUp(self):
        self.actor, self.peer = [
            get_user_model().objects.create_user(f"member{i}", email=f"member{i}@example.test", is_staff=True)
            for i in range(2)
        ]
        self.room = ChatRoom.objects.create(room_type="private")
        self.room.participants.add(self.actor, self.peer)
        self.url = reverse("messenger:send_room_message", args=[self.room.pk])
        self.command = {"client_message_id": str(uuid.uuid4()), "message": "Salom"}
        self.client.force_login(self.actor)
        self.notify = self.enterContext(patch("messenger.tasks.send_telegram_notification.delay"))
        for scope in (f"changes:{self.actor.pk}:{self.room.pk}", f"frames:{self.actor.pk}"):
            key = f"realtime:v1:{scope}"
            cache.delete(key)
            self.addCleanup(cache.delete, key)

    def test_csrf_conflict_and_channel_failure(self):
        secure = Client(enforce_csrf_checks=True)
        secure.force_login(self.actor)
        self.assertEqual(secure.post(self.url, self.command, content_type="application/json").status_code, 403)
        with patch("messenger.commands.get_channel_layer", side_effect=OSError):
            first = self.client.post(self.url, self.command, content_type="application/json")
        self.assertEqual(first.status_code, 201)
        replay = self.client.post(self.url, self.command, content_type="application/json")
        self.assertEqual(replay.status_code, 200)
        self.assertEqual(first.json()["message"]["id"], replay.json()["message"]["id"])
        conflict = self.client.post(self.url, self.command | {"message": "Other"}, content_type="application/json")
        self.assertEqual(conflict.status_code, 409)
        self.assertEqual(ChatOperationReceipt.objects.count(), 1)
        self.assertEqual(ChatEventOutbox.objects.count(), 1)
        self.notify.assert_called_once()

    async def connect(self, actor):
        ws = WebsocketCommunicator(application, f"/ws/chat/{self.room.pk}/", headers=await socket_headers(actor))
        self.assertTrue((await ws.connect())[0])
        return ws

    async def test_retry_across_ws_and_http_delivers_only_one_peer_message(self):
        from asgiref.sync import sync_to_async
        sender, peer = await self.connect(self.actor), await self.connect(self.peer)
        try:
            await sender.send_json_to(self.command)
            accepted = await sender.receive_json_from(timeout=5)
            self.assertEqual((await peer.receive_json_from(timeout=5))["id"], accepted["id"])
            retry = await sync_to_async(self.client.post)(self.url, self.command, content_type="application/json")
            self.assertEqual(retry.status_code, 200)
            await sender.send_json_to(self.command)
            self.assertTrue((await sender.receive_json_from())["replayed"])
            self.assertTrue(await peer.receive_nothing(timeout=0.2))
            self.assertEqual(await Message.objects.acount(), 1)
            self.notify.assert_called_once()
        finally:
            await sender.disconnect()
            await peer.disconnect()

    def test_v2_binds_room_and_operation(self):
        data = dict(v=2, request_id=str(uuid.uuid4()), type="message.send", room_id=str(self.room.public_id),
                    operation_id=str(uuid.uuid4()), payload=dict(text="Hi", client_message_id=str(uuid.uuid4())))
        result = self.client.post(self.url, data, content_type="application/json")
        self.assertEqual(result.status_code, 201)
        self.assertEqual(result.json()["message"]["operation_id"], data["operation_id"])
        data["request_id"] = str(uuid.uuid4())
        self.assertEqual(self.client.post(self.url, data, content_type="application/json").status_code, 200)
        data["room_id"] = str(uuid.uuid4())
        self.assertEqual(self.client.post(self.url, data, content_type="application/json").status_code, 404)

    def test_file_retry_does_not_store_twice(self):
        from library.test_resources import pdf_upload
        from pathlib import Path
        url = reverse("messenger:upload_message_attachment")
        with tempfile.TemporaryDirectory() as media, self.settings(PRIVATE_MEDIA_ROOT=media):
            for _ in range(2):
                result = self.client.post(url, dict(room_id=self.room.pk, file=pdf_upload(), client_message_id="file-1"))
                self.assertEqual(result.status_code, 200)
            self.assertTrue(result.json()["replayed"])
            self.assertEqual(len([x for x in Path(media).rglob("*") if x.is_file()]), 1)
            self.assertEqual(Message.objects.count(), 1)
