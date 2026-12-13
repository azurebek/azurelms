import json
import logging
import asyncio
import uuid
from core.realtime import SessionConsumer
from core import realtime_limits as limits
from channels.db import database_sync_to_async
from asgiref.sync import sync_to_async
from django.contrib.auth import get_user_model
from .commands import submit, project
from .access import user_can_access_room
from .models import AIResponseRun, ChatRoom, Message

from .protocol import CommandError, parse_command, positive_id

logger = logging.getLogger("messenger.protocol")
User = get_user_model()

class InboxConsumer(SessionConsumer):
    async def connect(self):
        self.inbox = f"inbox_{self.actor_pk}"
        await self.channel_layer.group_add(self.inbox, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "inbox"):
            await self.channel_layer.group_discard(self.inbox, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        if text_data in ('{"action":"ping"}', '{"action": "ping"}'):
            await self.send(text_data=json.dumps({"event_type": "pong"}))
        else:
            await self.command_error("invalid_command")

    async def inbox_hint(self, event):
        if event["recipient_id"] == self.actor_pk:
            await self.send(text_data=json.dumps({"event_type": "inbox_changed", "cursor": event["cursor"]}))


class ChatConsumer(SessionConsumer):
    # WebSocket yopilish kodi: ruxsat sessiya davomida bekor qilindi.
    ACCESS_REVOKED_CLOSE_CODE = 4403

    async def connect(self):
        try:
            self.room_id = positive_id(self.scope['url_route']['kwargs']['room_id'])
        except CommandError:
            await self.close(code=4403)
            return
        self.room_group_name = f'chat_{self.room_id}'
        self.background_tasks = set()

        # 1. Autentifikatsiya tekshiruvi
        if not self.user or not self.user.is_authenticated:
            await self.close(code=self.ACCESS_REVOKED_CLOSE_CODE)
            return

        # 2. Avtorizatsiya tekshiruvi (Xonaga kirish ruxsati)
        if not await self.is_authorized():
            await self.close(code=self.ACCESS_REVOKED_CLOSE_CODE)
            return

        self.inbox = f"inbox_{self.actor_pk}"
        await self.channel_layer.group_add(self.inbox, self.channel_name)
        # Guruhga obuna bo'lish
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "inbox"):
            await self.channel_layer.group_discard(self.inbox, self.channel_name)
        # Guruhdan chiqish
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

    async def inbox_hint(self, event):
        if event["recipient_id"] == self.actor_pk and await self.authorize_delivery():
            await self.send(text_data=json.dumps({"event_type": "inbox_changed", "cursor": event["cursor"]}))

    async def command_error(self, code, retry_after_ms=None):
        logger.warning("messenger.command_denied %s", code)
        await super().command_error(code, retry_after_ms)

    async def receive(self, text_data=None, bytes_data=None):
        try:
            if bytes_data is not None:
                raise CommandError()
            data = parse_command(text_data)
        except CommandError as exc:
            await self.command_error(exc.code)
            return

        if not await self.authorize_delivery():
            return
        if data["action"] == "ping":
            await self.send(text_data=json.dumps({"event_type": "pong"}))
            return
        action = data.get("action")
        user = self.user
        if action == "retry_ai_response":
            try:
                wait = await sync_to_async(limits.mutation_delay)(user.pk, self.room_id)
            except limits.Unavailable:
                return await self.command_error("temporary_transport_failure", 1000)
            if wait:
                return await self.command_error("rate_limited", wait)
            retry_message_id = data.get("user_message_id")
            retry_payload = await self.get_retry_payload(user, self.room_id, retry_message_id)
            if not retry_payload:
                await self.send_ai_status(
                    status="failed",
                    user_message_id=retry_message_id,
                    message="Qayta urinish uchun xabar topilmadi.",
                )
                return

            self.enqueue_background_task(
                self.dispatch_ai_response(
                    room_id=retry_payload["room_id"],
                    student_id=user.id,
                    user_question=retry_payload["text"],
                    context_lesson_id=retry_payload["context_lesson_id"],
                    user_message_id=retry_payload["message_id"],
                    client_message_id=(
                        f"retry:{retry_payload['message_id']}:{uuid.uuid4().hex[:20]}"
                    ),
                    requested_skill_slug=retry_payload["requested_skill_slug"],
                )
            )
            return

        try:
            payload = await self.save_message(user, self.room_id, data)
        except CommandError as exc:
            return await self.command_error(exc.code, getattr(exc, "retry_after_ms", None))
        except Exception:
            logger.error("messenger.write_failed")
            return await self.command_error("temporary_transport_failure", 1000)
        await self.send(text_data=json.dumps(payload))

    async def message_reference(self, event):
        if event.get("exclude") == self.channel_name or not await self.authorize_delivery():
            return
        payload = await database_sync_to_async(project)(event["message_id"], self.user, self.room_id)
        if payload:
            await self.send(text_data=json.dumps(payload))

    # Guruhdan kelgan xabarni WebSocket orqali jo'natish
    async def chat_message(self, event):
        if not await self.authorize_delivery():
            return
        await self.project_event(event, "message")

    async def message_update(self, event):
        if not await self.authorize_delivery():
            return
        await self.project_event(event.get("payload") or {}, event.get("event_type") or "message_update")

    async def project_event(self, event, kind):
        pk = event.get("message_id") or event.get("id")
        if not pk:
            return
        payload = await database_sync_to_async(project)(pk, self.user, self.room_id)
        if payload:
            payload["event_type"] = kind
            await self.send(text_data=json.dumps(payload))

    async def ai_status(self, event):
        if not await self.authorize_delivery():
            return
        await self.send(text_data=json.dumps({
            'event_type': 'ai_status',
            'status': event.get('status'),
            'run_id': event.get('run_id'),
            'user_message_id': event.get('user_message_id'),
            'message': event.get('message') or '',
            'error_message': '',
        }))

    async def send_ai_status(self, *, status, user_message_id=None, message="", error_message=""):
        await self.send(text_data=json.dumps({
            'event_type': 'ai_status',
            'status': status,
            'user_message_id': user_message_id,
            'message': message,
            'error_message': error_message,
        }))

    async def authorize_delivery(self):
        if not await self.fresh():
            await self.revoke()
            return False
        # A read-only open socket must lose access too, not only the next sender.
        if await self.is_authorized():
            return True
        await self.send(text_data=json.dumps({
            "type": "access_revoked", "message": "Bu suhbatga kirish huquqingiz yakunlandi.",
        }))
        await self.close(code=self.ACCESS_REVOKED_CLOSE_CODE)
        return False

    def enqueue_background_task(self, coroutine):
        task = asyncio.create_task(coroutine)
        self.background_tasks.add(task)
        task.add_done_callback(self.background_tasks.discard)

    @database_sync_to_async
    def is_authorized(self):
        """Xonaga kirish huquqi — har safar DB holatidan hisoblanadi.

        `self.user` socket ochilgandagi nusxa: sessiya davomida hisob
        bloklangan bo'lsa ham undagi `is_active` eski qiymatda qoladi.
        Shuning uchun foydalanuvchi holati qayta o'qiladi (A0b).
        """
        user = self.user
        if not user or not user.is_authenticated:
            return False

        # `get_user_model()`, `type(user)` emas: Channels `scope["user"]` ni
        # `UserLazyObject` ichiga o'raydi va o'ram klassida `.objects` yo'q.
        # `type(user).objects` har ulanishda `AttributeError` berardi, ya'ni
        # messenger umuman ishlamasdi. Testlar buni ko'rmagan, chunki ular
        # scope'ga model nusxasini to'g'ridan-to'g'ri qo'yardi.
        fresh = get_user_model().objects.filter(pk=user.pk).first()
        if fresh is None or not fresh.is_active:
            return False

        room = ChatRoom.objects.filter(id=self.room_id).first()
        if room is None:
            return False
        return user_can_access_room(fresh, room)

    @database_sync_to_async
    def save_message(self, user, room_id, data):
        return submit(user, room_id, data, self.channel_name)

    @database_sync_to_async
    def get_retry_payload(self, user, room_id, message_id):
        try:
            message_id = int(message_id)
        except (TypeError, ValueError):
            return None
        message = (
            Message.objects.filter(id=message_id, room_id=room_id, sender=user, is_ai_response=False,
                                   room__room_type='ai', is_deleted=False)
            .only("id", "room_id", "text", "context_lesson_id")
            .first()
        )
        from .policy import visible_message
        if not message or not visible_message(message, user):
            return None
        latest_run = (
            AIResponseRun.objects.filter(user_message=message)
            .exclude(skill_slug="")
            .order_by("-created_at")
            .only("skill_slug")
            .first()
        )
        return {
            "message_id": message.id,
            "room_id": message.room_id,
            "text": message.text,
            "context_lesson_id": message.context_lesson_id,
            "requested_skill_slug": latest_run.skill_slug if latest_run else None,
        }

    @sync_to_async
    def dispatch_ai_response(
        self,
        room_id,
        student_id,
        user_question,
        context_lesson_id=None,
        user_message_id=None,
        client_message_id=None,
        requested_skill_slug=None,
    ):
        from .tasks import generate_ai_response

        try:
            generate_ai_response.delay(
                room_id=room_id,
                student_id=student_id,
                user_question=user_question,
                context_lesson_id=context_lesson_id,
                user_message_id=user_message_id,
                client_message_id=client_message_id,
                requested_skill_slug=requested_skill_slug,
            )
        except Exception:
            logger.warning("messenger.ai_dispatch_failed")
            return
