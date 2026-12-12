"""Shared cookie-auth transport for Messenger and live Classbook rooms."""
import asyncio
import json
import logging
import threading
import time
from importlib import import_module
from uuid import uuid4

from asgiref.sync import sync_to_async
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.conf import settings
from django.contrib.auth import BACKEND_SESSION_KEY, HASH_SESSION_KEY, SESSION_KEY, get_user_model
from django.utils.crypto import constant_time_compare

from . import realtime_limits as limits

logger = logging.getLogger("core.websocket")


@database_sync_to_async
def live_user(key, expected_pk):
    """Do not reuse AuthMiddlewareStack's cached session or cached user."""
    if not key:
        return None
    session = import_module(settings.SESSION_ENGINE).SessionStore(session_key=key)
    if (session.get(SESSION_KEY) != str(expected_pk)
            or session.get(BACKEND_SESSION_KEY) not in settings.AUTHENTICATION_BACKENDS):
        return None
    user = get_user_model().objects.filter(pk=expected_pk, is_active=True).first()
    if user and constant_time_compare(session.get(HASH_SESSION_KEY, ""), user.get_session_auth_hash()):
        return user
    return None


_guard = threading.Lock()
_slots = {}


def claim_local(actor, token):
    with _guard:
        tokens = _slots.setdefault(actor, set())
        if len(tokens) >= limits.MAX_SOCKETS:
            return False
        tokens.add(token)
        return True


def release_local(actor, token):
    with _guard:
        tokens = _slots[actor]
        tokens.remove(token)
        if not tokens:
            del _slots[actor]


class SessionConsumer(AsyncWebsocketConsumer):
    ACCESS_REVOKED_CLOSE_CODE = 4403
    closing = False
    local_token = None
    lease = None
    renewal = None

    async def __call__(self, scope, receive, send):
        try:
            await super().__call__(scope, receive, send)
        finally:
            if self.local_token:
                release_local(self.actor_pk, self.local_token)
            if self.renewal:
                self.renewal.cancel()
                await asyncio.gather(self.renewal, return_exceptions=True)
            if self.lease:
                try:
                    await sync_to_async(limits.socket_slot)(self.actor_pk, self.lease, release=True)
                except limits.Unavailable:
                    pass  # bounded by lease TTL

    async def fresh(self):
        try:
            self.user = await live_user(self.key, self.actor_pk)
        except Exception:
            logger.warning("websocket.session_unavailable")
            self.user = None
        return self.user is not None

    async def websocket_connect(self, event):
        scoped = self.scope.get("user")
        self.key = getattr(self.scope.get("session"), "session_key", None)
        self.actor_pk = getattr(scoped, "pk", None)
        if not self.actor_pk or not await self.fresh():
            return await self.close(4403)
        self.last_frame = time.monotonic()
        self.budget = limits.ConnectionBudget()
        token = uuid4().hex
        if not claim_local(self.actor_pk, token):
            return await self.close(1013, "connection_limit")
        self.local_token = token
        try:
            if await sync_to_async(limits.socket_slot)(self.actor_pk, token):
                return await self.close(1013, "connection_limit")
        except limits.Unavailable:
            return await self.close(1013, "temporary_transport_failure")
        self.lease = token
        await super().websocket_connect(event)
        if not self.closing:
            self.renewal = asyncio.create_task(self.renew())

    async def renew(self):
        while not self.closing:
            await asyncio.sleep(30)
            if time.monotonic() - self.last_frame >= 90:
                return await self.close(4408, "idle")
            if not await self.fresh():
                return await self.close(4403)
            try:
                if await sync_to_async(limits.socket_slot)(self.actor_pk, self.lease):
                    return await self.close(1013, "connection_limit")
            except limits.Unavailable:
                continue

    async def close(self, code=None, reason=None):
        if not self.closing:
            self.closing = True
            await super().close(code, reason)

    async def revoke(self):
        if not self.closing:
            await super().send(text_data=json.dumps({"event_type": "access_revoked", "type": "access_revoked"}))
            await self.close(4403)

    async def command_error(self, code, retry_after_ms=None):
        data = {"event_type": "error", "code": code}
        if retry_after_ms:
            data["retry_after_ms"] = max(1, min(retry_after_ms, 60000))
        await super().send(text_data=json.dumps(data))

    async def websocket_receive(self, event):
        self.last_frame = time.monotonic()
        if self.closing:
            return
        wait = self.budget.consume()
        if wait:
            await self.command_error("rate_limited", wait)
            return await self.close(1013, "rate_limited")
        if not await self.fresh():
            return await self.revoke()
        try:
            wait = await sync_to_async(limits.transport_delay)(self.actor_pk)
        except limits.Unavailable:
            if event.get("text") in ('{"action":"ping"}', '{"action": "ping"}'):
                return await super().websocket_receive(event)
            return await self.command_error("temporary_transport_failure", 1000)
        if wait:
            return await self.command_error("rate_limited", wait)
        await super().websocket_receive(event)

    async def send(self, text_data=None, bytes_data=None, close=False):
        if self.closing:
            return
        if not await self.fresh():
            return await self.revoke()
        await super().send(text_data, bytes_data, close)
