from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from uuid import uuid4

from channels.layers import get_channel_layer
from channels.testing import WebsocketCommunicator
from django.conf import settings
from django.contrib.sessions.models import Session
from django.core.cache import cache
from django.test import Client, SimpleTestCase, TransactionTestCase

from classbook.tests import ClassbookFixtureMixin
from messenger.models import ChatRoom, Message

from . import realtime_limits as limits
from .asgi import application


class WindowTests(SimpleTestCase):
    def test_burst_and_rolling_minute(self):
        budget = limits.ConnectionBudget()
        for window in range(6):
            with patch("core.realtime_limits.time.monotonic_ns", return_value=window * 10**10):
                for _ in range(30):
                    self.assertEqual(budget.consume(), 0)
                self.assertEqual(budget.consume(), 10000)
        with patch("core.realtime_limits.time.monotonic_ns", return_value=60 * 10**9):
            self.assertEqual(budget.consume(), 0)

    def test_mutation_is_scoped_and_transport_is_shared(self):
        actor = uuid4().hex
        for _ in range(10):
            self.assertEqual(limits.mutation_delay(actor, 1), 0)
        self.assertGreater(limits.mutation_delay(actor, 1), 0)
        self.assertEqual(limits.mutation_delay(actor, 2), 0)
        self.assertEqual(limits.mutation_delay(uuid4().hex, 1), 0)
        for _ in range(30):
            self.assertEqual(limits.transport_delay(actor), 0)
        self.assertGreater(limits.transport_delay(actor), 0)

    def test_concurrent_slot_claims_and_reuse(self):
        actor = uuid4().hex
        with ThreadPoolExecutor(max_workers=8) as pool:
            waits = list(pool.map(lambda n: limits.socket_slot(actor, str(n)), range(12)))
        self.assertEqual(waits.count(0), 6)
        first = str(waits.index(0))
        self.assertEqual(limits.socket_slot(actor, first), 0)
        self.assertGreater(limits.socket_slot(actor, "new"), 0)
        limits.socket_slot(actor, first, release=True)
        self.assertEqual(limits.socket_slot(actor, "new"), 0)

    def test_valkey_slots_are_shared_with_another_process(self):
        import subprocess
        import sys
        if not settings.CACHES["default"]["BACKEND"].endswith("RedisCache"):
            self.skipTest("requires the integration Valkey service")
        actor = uuid4().hex
        for i in range(5):
            self.assertEqual(limits.socket_slot(actor, str(i)), 0)
        code = """
import sys
from core.realtime_limits import socket_slot
assert socket_slot(sys.argv[1], 'six') == 0
assert socket_slot(sys.argv[1], 'seven') > 0
"""
        subprocess.run([sys.executable, "-c", code, actor], timeout=30, check=True)
        self.assertGreater(limits.socket_slot(actor, "local"), 0)

    def test_abandoned_slot_expires(self):
        import time
        actor = uuid4().hex
        with patch.object(limits, "LEASE_MS", 1000):
            for i in range(6):
                self.assertEqual(limits.socket_slot(actor, str(i)), 0)
            self.assertGreater(limits.socket_slot(actor, "new"), 0)
            time.sleep(1.1)
            self.assertEqual(limits.socket_slot(actor, "new"), 0)


class SessionTests(ClassbookFixtureMixin, TransactionTestCase):
    def setUp(self):
        super().setUp()
        self.live = self.start()
        self.room = ChatRoom.objects.create(room_type="group", cohort=self.cohort)
        self.room.participants.add(self.student)
        keys = [f"realtime:v1:{scope}" for scope in (
            f"frames:{self.student.pk}", f"connections:{self.student.pk}",
            f"changes:{self.student.pk}:{self.room.pk}",
        )]
        cache.delete_many(keys)
        self.addCleanup(cache.delete_many, keys)
        self.client.force_login(self.student)
        self.session_key = self.client.session.session_key

    def socket(self, family, key=None):
        path = f"/ws/chat/{self.room.pk}/" if family == "chat" else f"/ws/classbook/{self.live.pk}/"
        return WebsocketCommunicator(application, path, headers=[
            (b"origin", b"http://localhost:8000"),
            (b"cookie", f"{settings.SESSION_COOKIE_NAME}={key or self.session_key}".encode()),
        ])

    async def pair(self):
        sockets = [self.socket("chat"), self.socket("classbook")]
        for ws in sockets:
            self.assertTrue((await ws.connect(timeout=5))[0])
        return sockets

    async def assert_revoked(self, ws):
        event = await ws.receive_output(timeout=5)
        if event["type"] == "websocket.send":
            import json
            self.assertEqual(json.loads(event["text"])["event_type"], "access_revoked")
            event = await ws.receive_output(timeout=5)
        self.assertEqual(event["code"], 4403)
        await ws.disconnect()

    async def test_password_change_closes_next_command_on_both(self):
        chat, live = await self.pair()
        self.student.set_unusable_password()
        await self.student.asave(update_fields=["password"])
        await chat.send_json_to({"action": "message", "message": "x", "client_message_id": "new"})
        await live.send_json_to({"action": "ping"})
        for ws in (chat, live):
            await self.assert_revoked(ws)
        self.assertFalse(await Message.objects.filter(room=self.room).aexists())

    async def test_session_delete_closes_next_outbound_on_both(self):
        from classbook.realtime import session_group_name
        chat, live = await self.pair()
        await Session.objects.filter(pk=self.session_key).adelete()
        await get_channel_layer().group_send(f"chat_{self.room.pk}", {
            "type": "chat_message", "message": "private", "sender_id": 1,
        })
        await get_channel_layer().group_send(session_group_name(self.live.pk), {
            "type": "classbook_event", "event_type": "private",
        })
        for ws in (chat, live):
            await self.assert_revoked(ws)

    async def test_logout_and_inactive_user(self):
        for operation in ("logout", "inactive"):
            client = Client()
            await client.aforce_login(self.student)
            key = client.cookies[settings.SESSION_COOKIE_NAME].value
            sockets = [self.socket(family, key) for family in ("chat", "classbook")]
            for ws in sockets:
                self.assertTrue((await ws.connect(timeout=5))[0])
            if operation == "logout":
                await client.alogout()
            else:
                self.student.is_active = False
                await self.student.asave(update_fields=["is_active"])
            for ws in sockets:
                await ws.send_json_to({"action": "ping"})
                await self.assert_revoked(ws)

    async def test_six_across_families_then_reuse(self):
        sockets = []
        try:
            for _ in range(3):
                sockets.extend(await self.pair())
            denied = self.socket("chat")
            self.assertEqual(await denied.connect(timeout=5), (False, 1013))
            await denied.disconnect()
            await sockets.pop().disconnect()
            accepted = self.socket("chat")
            self.assertTrue((await accepted.connect(timeout=5))[0])
            sockets.append(accepted)
        finally:
            for ws in sockets:
                await ws.disconnect()

    async def test_deleted_session_cannot_open_socket_even_with_injected_user(self):
        await Session.objects.filter(pk=self.session_key).adelete()
        for family in ("chat", "classbook"):
            ws = self.socket(family)
            ws.scope["user"] = self.student
            self.assertEqual(await ws.connect(timeout=5), (False, 4403))
            await ws.disconnect()

    async def test_mutation_failure_does_not_persist(self):
        chat = self.socket("chat")
        self.assertTrue((await chat.connect())[0])
        try:
            for result, code in ((limits.Unavailable(), "temporary_transport_failure"),
                                 (4000, "rate_limited")):
                with patch("core.realtime_limits.mutation_delay", side_effect=[result]):
                    await chat.send_json_to({"message": "hello", "client_message_id": "c-1"})
                    error = await chat.receive_json_from()
                    self.assertEqual(error["code"], code)
                    self.assertTrue(0 < error["retry_after_ms"] <= 60000)
            self.assertFalse(await Message.objects.filter(room=self.room).aexists())
        finally:
            await chat.disconnect()

    async def test_cache_failure_denies_new_connections_and_writes_but_not_ping(self):
        chat, live = await self.pair()
        with patch("core.realtime_limits._consume", side_effect=limits.Unavailable):
            denied = self.socket("classbook")
            self.assertEqual(await denied.connect(timeout=5), (False, 1013))
            await denied.disconnect()
            await chat.send_json_to({"message": "x", "client_message_id": "z"})
            self.assertEqual((await chat.receive_json_from())["code"], "temporary_transport_failure")
            for ws in (chat, live):
                await ws.send_json_to({"action": "ping"})
                self.assertEqual((await ws.receive_json_from())["event_type"], "pong")
        self.assertFalse(await Message.objects.filter(room=self.room).aexists())
        for ws in (chat, live):
            await ws.disconnect()


class FloodTests(SimpleTestCase):
    async def test_raw_budget_precedes_decode_and_limits_auth_work_after_close(self):
        from unittest.mock import AsyncMock
        from messenger.consumers import ChatConsumer

        for frame in ({"bytes": b"x"}, {"text": "{"}, {"text": '{"message":"x","client_message_id":"same"}'}):
            consumer = ChatConsumer()
            consumer.actor_pk = 1
            consumer.budget = limits.ConnectionBudget()
            consumer.fresh = AsyncMock(return_value=True)
            consumer.receive = AsyncMock()
            consumer.base_send = AsyncMock()
            with patch("core.realtime.limits.transport_delay", return_value=0) as transport, \
                    patch("core.realtime_limits.time.monotonic_ns", return_value=0):
                for _ in range(10000):
                    await consumer.websocket_receive(frame)
            self.assertEqual(consumer.fresh.await_count, 30)
            self.assertEqual(consumer.receive.await_count, 30)
            self.assertEqual(transport.call_count, 30)
            self.assertTrue(consumer.closing)
            self.assertEqual(consumer.base_send.await_args.args[0]["code"], 1013)
