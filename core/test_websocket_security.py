from unittest.mock import AsyncMock, patch

from channels.testing import WebsocketCommunicator
from django.core.exceptions import ImproperlyConfigured
from django.core.management import call_command, get_commands, load_command_class
from django.test import SimpleTestCase, override_settings

from core.asgi import application


class SocketBoundaryTests(SimpleTestCase):
    def test_runserver_reads_both_limits(self):
        command = load_command_class(get_commands()["runserver"], "runserver")
        with patch.object(command, "run") as run:
            call_command(command, use_reloader=False)
        run.assert_called_once()
        self.assertEqual(command.websocket_max_frame_size, 65536)
        self.assertEqual(command.websocket_max_message_size, 65536)

    def test_configuration_fails_closed_without_logging_values(self):
        from core.socket_config import checked_origins

        for invalid in ("*", "https://*.invalid", "http://.host", "ws://host",
                        "https://host/", "http://host?", "https://host#x",
                        "https://private@host", "http://host:", "http://host:99999",
                        "http://host :80", "https://host;param", "https://[::1]more"):
            with self.subTest(invalid=invalid), self.assertRaises(ImproperlyConfigured) as error:
                checked_origins([invalid])
            self.assertNotIn(invalid, str(error.exception))
        with self.assertRaises(ImproperlyConfigured):
            checked_origins([])

    @override_settings(ALLOWED_HOSTS=["*"])
    async def test_both_routes_deny_before_auth_without_logging_request(self):
        for path in ("/ws/chat/1/", "/ws/classbook/1/"):
            for origins, reason in (
                ([], "missing"), ([b"null"], "null"),
                ([b"http://localhost:8000"] * 2, "malformed"),
                ([b"https://private.invalid:bad"], "malformed"),
                ([b"http://localhost:8000/path"], "malformed"),
                ([b"https://foreign.invalid"], "not_allowed"),
                ([b"http://localhost:8001"], "not_allowed"),
                ([b"https://localhost:8000"], "not_allowed"),
            ):
                headers = [(b"origin", value) for value in origins] + [(b"cookie", b"private")]
                ws = WebsocketCommunicator(application, path, headers=headers)
                with patch("channels.auth.get_user", new_callable=AsyncMock) as auth, \
                        self.assertLogs("core.websocket", "WARNING") as logs:
                    self.assertFalse((await ws.connect())[0])
                    await ws.disconnect()
                    auth.assert_not_awaited()
                self.assertEqual([r.getMessage() for r in logs.records], [f"websocket.origin_denied {reason}"])
                self.assertEqual(logs.records[0].reason, reason)

    async def test_exact_sites_and_proxy_https_with_default_port(self):
        from core.websocket import BodyFreeOriginValidator

        sites = ["https://lms.example", "https://demo.ngrok-free.app", "http://192.168.0.2:8000",
                 "http://localhost:8000", "http://127.0.0.1:8000", "https://[::1]"]
        for value in sites + ["https://LMS.example:443"]:
            inner = AsyncMock()
            wrapped = BodyFreeOriginValidator(inner, sites)
            scope = {"type": "websocket", "scheme": "ws", "headers": [(b"origin", value.encode())]}
            await wrapped(scope, AsyncMock(), AsyncMock())
            inner.assert_awaited_once()
