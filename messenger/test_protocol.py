import json
from unittest.mock import AsyncMock, patch
from uuid import uuid4

from channels.testing import WebsocketCommunicator
from channels.generic.websocket import AsyncWebsocketConsumer
from django.test import SimpleTestCase

from .command_http import MessengerBodyLimit
from .consumers import ChatConsumer
from .protocol import CommandError, parse_command


class CommandTests(SimpleTestCase):
    def test_normalized_legacy_v1_v2_retry(self):
        base = dict(message=" e\u0301\r\n✅ ", client_message_id="1790000000000-abc",
                    context_lesson_id="3", ai_skill="auto")
        command = parse_command(json.dumps(base))
        self.assertEqual(command["message"], "é\n✅")
        self.assertEqual(command["context_lesson_id"], 3)
        self.assertEqual(command, parse_command(json.dumps(dict(base, action="message", sender_id=52))))
        self.assertEqual(parse_command('{"action":"retry_ai_response","user_message_id":"7"}')["user_message_id"], 7)
        value = dict(v=2, type="message.send", request_id=str(uuid4()), operation_id=str(uuid4()),
                     room_id=str(uuid4()), payload=dict(text="Salom", client_message_id=str(uuid4())))
        self.assertEqual(parse_command(json.dumps(value))["operation_id"], value["operation_id"])
        value["payload"]["extra"] = True
        with self.assertRaises(CommandError):
            parse_command(json.dumps(value))

    def test_limits_and_closed_schema(self):
        base = dict(message="😀" * 4000, client_message_id="x")
        self.assertEqual(len(parse_command(json.dumps(base))["message"]), 4000)
        for fields in (dict(message="😀"*4001), dict(message="\ud800"), dict(message=False),
                       dict(message="\x00"), dict(message=" "), dict(action="custom"),
                       dict(client_message_id="legacy:a"), dict(client_message_id="a"*81),
                       dict(context_lesson_id=True), dict(context_lesson_id=2**63),
                       dict(ai_skill="s"*81), dict(sender_id=1), dict(extra=True)):
            with self.assertRaises(CommandError):
                parse_command(json.dumps(base | fields))
        for raw in ("", "{", "[]", "null", "3", '{"action":"invalid","action":"ping"}',
                    '{"message":"a"}', '{"action":"ping"}' + " " * 65536, "["*1000):
            with self.assertRaises(CommandError):
                parse_command(raw)

    async def test_binary_and_invalid_frames_have_no_effect(self):
        async def accept_for_parser(consumer, event):
            await consumer.accept()

        with patch.object(ChatConsumer, "websocket_connect", accept_for_parser), \
                patch.object(ChatConsumer, "websocket_receive", AsyncWebsocketConsumer.websocket_receive), \
                patch.object(ChatConsumer, "is_authorized", new_callable=AsyncMock) as access, \
                patch.object(ChatConsumer, "save_message", new_callable=AsyncMock) as writer, \
                self.assertLogs("messenger.protocol", "WARNING") as logs:
            ws = WebsocketCommunicator(ChatConsumer.as_asgi(), "/ws/chat/1/")
            self.assertTrue((await ws.connect())[0])
            for incoming in ({"bytes_data": b"secret"}, {"text_data": "secret"}, {"text_data": "[]"}):
                await ws.send_to(**incoming)
                self.assertEqual((await ws.receive_json_from())["code"], "invalid_command")
            await ws.disconnect()
            writer.assert_not_awaited()
            access.assert_not_awaited()
            self.assertNotIn("secret", str(logs.output))


class BodyBoundaryTests(SimpleTestCase):
    async def request(self, chunks, length=None, path="/messenger/api/widget-ai/message/"):
        headers = [] if length is None else [(b"content-length", length)]
        scope = {"path": path, "method": "POST", "headers": headers}
        source = AsyncMock(side_effect=[
            {"type": "http.request", "body": chunk, "more_body": i + 1 < len(chunks)}
            for i, chunk in enumerate(chunks)
        ])
        inner, send = AsyncMock(), AsyncMock()
        await MessengerBodyLimit(inner)(scope, source, send)
        return inner, source, send

    async def test_declared_oversize_before_read_and_actual_size_before_django(self):
        for length in (None, b"1", b"65537", b"invalid"):
            with self.assertLogs("messenger.protocol", "WARNING"):
                inner, source, send = await self.request([b"a"*65536, b"x"], length)
            inner.assert_not_awaited()
            self.assertEqual(send.await_args_list[0].args[0]["status"], 413)
            self.assertEqual(source.await_count, 2 if length in (None, b"1") else 0)

    async def test_replay_exact_limit_and_exclude_only_upload(self):
        inner, _, _ = await self.request([b"a"*65535, b"x"], b"65536")
        event = await inner.await_args.args[1]()
        self.assertEqual(event["body"], b"a"*65535 + b"x")
        path = "/messenger/api/messages/upload/"
        inner, source, _ = await self.request([], b"90000", path)
        self.assertIs(inner.await_args.args[1], source)
        with self.assertLogs("messenger.protocol", "WARNING"):
            inner, _, _ = await self.request([], b"90000", path + "more/")
            inner.assert_not_awaited()

    def test_proxy_matches_the_same_post_scope_and_exclusion(self):
        from django.conf import settings
        from pathlib import Path

        config = (Path(settings.BASE_DIR) / "deploy/Caddyfile").read_text(encoding="utf8")
        section = config.split("@messengerCommands {", 1)[1].split("# Public media", 1)[0]
        for line in ("method POST", "path /messenger/*", "not path /messenger/api/messages/upload/",
                     "request_body @messengerCommands {", "max_size 65536"):
            self.assertIn(line, section)

    async def test_global_asgi_blocks_before_django(self):
        from channels.testing import HttpCommunicator
        from core.asgi import application

        for path in ("/messenger/api/widget-ai/message/", "/messenger/api/messages/1/edit/",
                     "/messenger/api/messages/1/delete/", "/messenger/api/rooms/1/pin/",
                     "/messenger/api/ai-feedback/1/", "/messenger/ai/new/"):
            request = HttpCommunicator(application, "POST", path, body=b"x" * 65537)
            with self.assertLogs("messenger.protocol", "WARNING"):
                result = await request.get_response()
            self.assertEqual(result["status"], 413)
            self.assertEqual(json.loads(result["body"])["code"], "message_too_large")
