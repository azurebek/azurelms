"""Bound selected ASGI HTTP bodies before Django can spool them."""


class HttpBodyLimit:
    limit = 0

    def __init__(self, application):
        self.application = application

    async def __call__(self, scope, receive, send):
        if not self.applies(scope):
            return await self.application(scope, receive, send)
        for key, value in scope.get("headers", []):
            if key.lower() == b"content-length" and (
                not value.isdigit() or len(value) > 19 or int(value) > self.limit
            ):
                return await self.reject(send)

        body = bytearray()
        while True:
            event = await receive()
            if event["type"] == "http.disconnect":
                return
            chunk = event.get("body", b"")
            if len(body) + len(chunk) > self.limit:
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
