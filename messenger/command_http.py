"""Cap Messenger commands before Django spools a request to disk."""
import logging

from .protocol import COMMAND_BYTES

logger = logging.getLogger("messenger.protocol")
UPLOAD = "/messenger/api/messages/upload/"


class MessengerBodyLimit:
    def __init__(self, application):
        self.application = application

    async def __call__(self, scope, receive, send):
        path = scope["path"]
        if scope["method"] != "POST" or not path.startswith("/messenger/") or path == UPLOAD:
            return await self.application(scope, receive, send)

        for key, value in scope.get("headers", []):
            if key.lower() == b"content-length":
                if not value.isdigit() or len(value) > 19 or int(value) > COMMAND_BYTES:
                    return await self.reject(send)

        body = bytearray()
        while True:
            event = await receive()
            if event["type"] == "http.disconnect":
                return
            chunk = event.get("body", b"")
            if len(body) + len(chunk) > COMMAND_BYTES:
                return await self.reject(send)
            body.extend(chunk)
            if not event.get("more_body"):
                break

        async def replay():
            nonlocal body
            if body is None:
                return await receive()
            data, body = bytes(body), None
            return {"type": "http.request", "body": data, "more_body": False}

        return await self.application(scope, replay, send)

    @staticmethod
    async def reject(send):
        logger.warning("messenger.command_denied message_too_large")
        await send({"type": "http.response.start", "status": 413,
                    "headers": [(b"content-type", b"application/json"), (b"cache-control", b"no-store")]})
        await send({"type": "http.response.body", "body": b'{"code":"message_too_large"}'})
