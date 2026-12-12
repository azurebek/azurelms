"""Real Django test sessions for ASGI communicators."""
from channels.db import database_sync_to_async
from django.conf import settings
from django.test import Client


@database_sync_to_async
def session_for(user):
    client = Client()
    client.force_login(user)
    return client.session


async def socket_headers(user):
    session = await session_for(user)
    return [
        (b"origin", b"http://localhost:8000"),
        (b"cookie", f"{settings.SESSION_COOKIE_NAME}={session.session_key}".encode()),
    ]
