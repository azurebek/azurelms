"""Cap Messenger commands before Django spools a request to disk."""
import logging

from core.http_body_limit import HttpBodyLimit

from .protocol import COMMAND_BYTES

logger = logging.getLogger("messenger.protocol")
UPLOAD = "/messenger/api/messages/upload/"


class MessengerBodyLimit(HttpBodyLimit):
    limit = COMMAND_BYTES

    def applies(self, scope):
        path = scope["path"]
        return scope["method"] == "POST" and path.startswith("/messenger/") and path != UPLOAD

    @staticmethod
    async def reject(send):
        logger.warning("messenger.command_denied message_too_large")
        await send({"type": "http.response.start", "status": 413,
                    "headers": [(b"content-type", b"application/json"), (b"cache-control", b"no-store")]})
        await send({"type": "http.response.body", "body": b'{"code":"message_too_large"}'})
