"""Shared WS/HTTP admission, response projection and post-commit effects."""
import logging

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction

from courses.models import Lesson
from .access import user_can_use_lesson_context
from .models import Message, AIResponseRun, MessengerEventTransportRoute
from .policy import visible_message
from .writer import Rejected, send_message

logger = logging.getLogger(__name__)


def project(pk, user, room_id):
    from .views import _message_payload
    message = Message.objects.select_related("sender", "room").filter(pk=pk, room_id=room_id).first()
    if not message or not visible_message(message, user):
        return None
    run = None
    if message.is_ai_response and message.room.room_type == "ai":
        run = AIResponseRun.objects.filter(ai_message=message, room=message.room, student=user).order_by("-pk").first()
    return dict(_message_payload(message, user, run=run), room_id=room_id, room_name=message.room.name,
                event_type="message")


def notify_message(pk, skill=None, exclude=None):
    """Loss of the immediate hint must never turn a durable acceptance into a failure."""
    from .tasks import generate_ai_response, send_telegram_notification
    message = Message.objects.select_related("room", "sender").get(pk=pk)
    try:
        if not MessengerEventTransportRoute.objects.filter(pk=1, mode="v2").exists():
            async_to_sync(get_channel_layer().group_send)(
                f"chat_{message.room_id}", {"type": "message_reference", "message_id": pk, "exclude": exclude},
            )
    except Exception:
        logger.warning("messenger.hint_failed")
    if message.is_deleted or not message.sender_id:
        return
    try:
        if message.room.room_type == "ai":
            generate_ai_response.delay(
                room_id=message.room_id, student_id=message.sender_id, user_question=message.text,
                context_lesson_id=message.context_lesson_id, user_message_id=message.pk,
                client_message_id=message.client_message_id, requested_skill_slug=skill,
            )
        else:
            send_telegram_notification.delay(message.pk)
    except Exception:
        logger.warning("messenger.dispatch_failed")


def submit(user, room_id, command, channel=None):
    lesson = None
    if command.get("context_lesson_id"):
        lesson = Lesson.objects.select_related("module").filter(pk=command["context_lesson_id"]).first()
        if not lesson or not user_can_use_lesson_context(user, lesson):
            raise Rejected("context_unavailable")
    result = send_message(
        user_id=user.pk, room_id=room_id, nonce=command["client_message_id"], text=command["message"],
        operation_id=command.get("operation_id"), room_ref=command.get("room_id"),
        lesson=lesson, skill=command.get("ai_skill"),
    )
    if not result.replay:
        transaction.on_commit(lambda: notify_message(result.message.pk, command.get("ai_skill"), channel), robust=True)
    payload = project(result.message.pk, user, room_id)
    if not payload:
        raise Rejected("access_revoked")
    payload.update(replayed=result.replay, operation_id=str(result.message.operation_receipt.operation_id))
    if command.get("v") == 2:
        payload.update(v=2, type="message.accepted", request_id=command["request_id"],
                       room_ref=str(result.message.room.public_id))
    return payload


def failure(exc):
    from django.http import JsonResponse
    status = {"access_revoked": 404, "idempotency_conflict": 409, "idempotency_key_expired": 409,
              "room_read_only": 409, "rate_limited": 429, "temporary_transport_failure": 503}.get(exc.code, 400)
    return JsonResponse({"status": "error", "code": exc.code,
                         "retry_after_ms": getattr(exc, "retry_after_ms", None)}, status=status)
