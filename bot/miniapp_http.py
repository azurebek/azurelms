from django.urls import reverse

from core.http_body_limit import HttpBodyLimit

from .miniapp import MAX_BODY_BYTES


class MiniAppBodyLimit(HttpBodyLimit):
    limit = MAX_BODY_BYTES

    def applies(self, scope):
        if scope["method"] != "POST":
            return False
        auth_path = reverse("bot:miniapp_auth")
        return scope["path"] in (auth_path, auth_path.rstrip("/"))

    @staticmethod
    async def reject(send):
        await send({
            "type": "http.response.start", "status": 413,
            "headers": [(b"content-type", b"application/json"),
                        (b"cache-control", b"private, no-store, max-age=0"), (b"vary", b"Cookie")],
        })
        await send({"type": "http.response.body", "body": b'{"status":"error","code":"size"}'})
