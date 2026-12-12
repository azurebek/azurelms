"""Single durable boundary for Messenger sends. Serialize each room on its row."""
import hashlib
import hmac
import json
import uuid
from dataclasses import dataclass

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils.crypto import constant_time_compare

from core import realtime_limits
from .access import user_can_access_room, user_can_use_lesson_context
from .models import (
    ChatEventOutbox, ChatOperationReceipt, ChatRoom, Message, MessengerActorSubject, MessengerEventTransportRoute,
)
from .baseline import prepare_locked
from .history import HistoryConflict
from .policy import may_generate, visible_messages
from .protocol import CommandError, client_id, message_text

BRIDGE = uuid.UUID("91028ec4-b3ba-4d22-9bb5-d894bd8b3474")
HASH_VERSION = "message.send.v1"


class Rejected(CommandError):
    def __init__(self, code, retry_after_ms=None):
        self.retry_after_ms = retry_after_ms
        super().__init__(code)


@dataclass(frozen=True)
class Result:
    message: Message
    replay: bool


def fingerprint(data, key_id=None):
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    for secret in [settings.SECRET_KEY, *settings.SECRET_KEY_FALLBACKS]:
        key = hmac.digest(secret.encode(), b"messenger.send.hmac.v1", "sha256")
        ref = hashlib.sha256(key).hexdigest()[:16]
        if key_id is None or constant_time_compare(ref, key_id):
            return ref, hmac.digest(key, raw, "sha256").hex()
    raise Rejected("idempotency_key_expired")


def bridge(actor_id, room_id, nonce):
    return uuid.uuid5(BRIDGE, f"legacy-v1:{actor_id}:{room_id}:{nonce}")


def lock_room(pk):
    room = ChatRoom.objects.select_for_update().filter(pk=pk).first()
    if not room:
        raise Rejected("access_revoked")
    return room


def append_event(room, message, event_type):
    """Called within the same transaction and room lock as the mutation."""
    from .runtime import ready
    if not ready():
        raise Rejected("temporary_transport_failure", 1000)
    route, _ = MessengerEventTransportRoute.objects.get_or_create(pk=1)
    if route.admission_paused:
        raise Rejected("temporary_transport_failure", 1000)
    cursor = room.next_event_cursor
    event = ChatEventOutbox.objects.create(
        room=room, event_id=uuid.uuid5(room.public_id, f"event:{cursor}"), event_cursor=cursor,
        event_type=event_type, message=message, version=message.version,
        message_sequence=message.sequence if event_type == "message.created" else None,
        transport_generation=route.generation,
        status="pending" if route.mode == "v2" else "compatibility_only",
    )
    room.next_event_cursor += 1
    room.save(update_fields=["next_event_cursor", "updated_at"])
    return event


def _digest_file(upload):
    if upload is None:
        return []
    digest = hashlib.sha256()
    for chunk in upload.chunks():
        digest.update(chunk)
    upload.seek(0)
    return [digest.hexdigest(), upload.name, upload.size, upload.content_type]


def _perform(room, *, actor, nonce, operation_id, subject, actor_kind, scope, text, lesson, skill, upload):
    data = {
        "command": HASH_VERSION, "room": str(room.public_id), "text": text, "reply": None,
        "attachments": _digest_file(upload), "context": lesson.pk if lesson else None, "skill": skill or None,
    }
    identity = dict(actor_subject=subject, service_scope=scope, actor_kind=actor_kind)
    receipt = ChatOperationReceipt.objects.filter(operation_id=operation_id, **identity).first()
    existing = Message.objects.filter(room=room, sender=actor, client_message_id=nonce).first()
    if existing and not receipt and actor:
        if not visible_messages(room, actor).filter(pk=existing.pk).exists():
            raise Rejected("access_revoked")
        # An occupied alias cannot be repurposed by retrying this operation with a fresh alias.
        key_id, digest = fingerprint(data)
        ChatOperationReceipt.objects.create(
            **identity, operation_id=operation_id, room=room, client_message_id=nonce,
            command_type="message.send", key_id=key_id, hash_version=HASH_VERSION,
            payload_hash=digest, status="rejected", error_code="idempotency_conflict", result_kind="error",
        )
        return Rejected("idempotency_conflict")
    if receipt or existing:
        if not (receipt and existing and receipt.pk == existing.operation_receipt_id
                and receipt.room_id == room.pk and receipt.client_message_id == nonce
                and receipt.status == "accepted" and receipt.hash_version == HASH_VERSION):
            raise Rejected("idempotency_conflict")
        if actor and not visible_messages(room, actor).filter(pk=existing.pk).exists():
            raise Rejected("access_revoked")
        if receipt.compacted_at:
            raise Rejected("idempotency_key_expired")
        _, expected = fingerprint(data, receipt.key_id)
        if not constant_time_compare(expected, receipt.payload_hash):
            raise Rejected("idempotency_conflict")
        return Result(existing, True)

    if actor:
        try:
            wait = realtime_limits.mutation_delay(actor.pk, room.pk)
        except realtime_limits.Unavailable:
            raise Rejected("temporary_transport_failure", 1000) from None
        if wait:
            raise Rejected("rate_limited", wait)

    from .runtime import ready
    if not ready() or MessengerEventTransportRoute.objects.filter(pk=1, admission_paused=True).exists():
        raise Rejected("temporary_transport_failure", 1000)
    try:
        prepare_locked(room)
    except HistoryConflict:
        raise Rejected("temporary_transport_failure") from None
    key_id, digest = fingerprint(data)
    message_id = uuid.uuid4()
    sequence = room.next_sequence
    receipt = ChatOperationReceipt.objects.create(
        **identity, operation_id=operation_id, room=room, client_message_id=nonce, command_type="message.send",
        key_id=key_id, hash_version=HASH_VERSION, payload_hash=digest, result_kind="message",
        result_id=message_id, result_version=1, message_sequence=sequence, event_cursor=room.next_event_cursor,
    )
    fields = {}
    if upload:
        fields.update(attachment=upload, attachment_name=upload.name[:255],
                      attachment_content_type=(upload.content_type or "")[:120], attachment_size=upload.size)
    kind = {"ai_worker": "ai", "system": "system"}.get(actor_kind, "attachment" if upload else "text")
    message = Message.objects.create(
        public_id=message_id, room=room, sender=actor, text=text, sequence=sequence, kind=kind,
        is_ai_response=kind == "ai", client_message_id=nonce, client_payload_hash=digest,
        key_id=key_id, hash_version=HASH_VERSION, operation_receipt=receipt,
        idempotency_origin="client_supplied", context_lesson=lesson, **fields,
    )
    room.next_sequence += 1
    room.last_message = message
    room.last_activity_at = message.created_at
    if room.status == "draft":
        room.status = "active"
    room.save(update_fields=["last_message", "last_activity_at", "next_sequence", "status", "updated_at"])
    append_event(room, message, "message.created")
    if actor and room.kind == "ai_private" and not room.source_key:
        from .access import maybe_name_ai_room_from_first_prompt
        maybe_name_ai_room_from_first_prompt(room, text)
    return Result(message, False)


def send_message(**kwargs):
    result = _send_locked(**kwargs)
    if isinstance(result, Rejected):
        raise result
    return result


@transaction.atomic
def _send_locked(*, user_id, room_id, nonce, text, operation_id=None, room_ref=None, lesson=None,
                 skill=None, upload=None):
    nonce = client_id(nonce)
    text = message_text(text) if text or not upload else ""
    # Use the same lock order as AI draft allocation and widget provisioning.
    actor = get_user_model().objects.select_for_update().filter(pk=user_id, is_active=True).first()
    if not actor:
        raise Rejected("access_revoked")
    room = lock_room(room_id)
    if room_ref and str(room.public_id) != str(room_ref):
        raise Rejected("access_revoked")
    if not user_can_access_room(actor, room):
        raise Rejected("access_revoked")
    if room.status not in {"active", "draft"}:
        raise Rejected("room_read_only")
    if lesson and not user_can_use_lesson_context(actor, lesson):
        raise Rejected("context_unavailable")
    if not room.public_id:
        raise Rejected("temporary_transport_failure")
    subject, _ = MessengerActorSubject.objects.get_or_create(user=actor)
    return _perform(
        room, actor=actor, nonce=nonce, operation_id=operation_id or bridge(actor.pk, room.public_id, nonce),
        subject=subject, actor_kind="user", scope=None, text=text, lesson=lesson,
        skill=skill, upload=upload,
    )


@transaction.atomic
def send_service_message(*, room_id, scope, key, text, ai=False, lesson=None, owner_id=None, prompt_id=None):
    room = lock_room(room_id)
    if not room.public_id or room.status not in {"active", "draft"}:
        raise Rejected("room_read_only")
    if ai and (not owner_id or not may_generate(room_id, owner_id, prompt_id)):
        raise Rejected("access_revoked")
    operation = uuid.uuid5(BRIDGE, f"service:{scope}:{key}")
    return _perform(
        room, actor=None, nonce=str(operation), operation_id=operation, subject=None,
        actor_kind="ai_worker" if ai else "system", scope=scope, text=text, lesson=lesson, skill=None, upload=None,
    )
