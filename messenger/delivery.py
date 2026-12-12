"""At-least-once transport of references, never stored message bodies."""
import uuid
from datetime import timedelta

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import connection, transaction
from django.db.models import Q
from django.utils import timezone

from .models import (
    ChatEventDelivery, ChatEventOutbox, MessengerEventTransportRoute, MessengerUserEvent, MessengerUserStream,
)
from .policy import visible_message
from .runtime import ready


def generation():
    if not ready():
        return None
    return MessengerEventTransportRoute.objects.filter(
        pk=1, mode="v2", admission_paused=False,
    ).values_list("generation", flat=True).first()


@transaction.atomic
def emit_user_event(recipient_id, room_id, key, event_type, transport_generation, room_event=None):
    stream, _ = MessengerUserStream.objects.select_for_update().get_or_create(recipient_id=recipient_id)
    if MessengerUserEvent.objects.filter(logical_key=key).exists():
        return False
    event = MessengerUserEvent.objects.create(
        recipient_id=recipient_id, room_id=room_id, user_event_cursor=stream.next_user_event_cursor,
        logical_key=key, room_event=room_event, event_type=event_type,
    )
    stream.next_user_event_cursor += 1
    stream.save(update_fields=["next_user_event_cursor"])
    ChatEventDelivery.objects.create(
        user_event=event, recipient_id=recipient_id, delivery_key=key, transport_generation=transport_generation,
    )
    return True


@transaction.atomic
def claim(model):
    current = generation()
    if not current:
        return None
    now = timezone.now()
    work = model.objects.select_for_update(skip_locked=connection.features.has_select_for_update_skip_locked)
    job = work.filter(
        Q(status="pending", available_at__lte=now) | Q(status="claimed", lease_expires_at__lte=now),
        transport_generation=current,
    ).order_by("available_at", "pk").first()
    if job:
        job.status, job.lease_token = "claimed", uuid.uuid4()
        job.lease_expires_at = now + timedelta(seconds=60)
        job.attempt += 1
        job.save(update_fields=["status", "lease_token", "lease_expires_at", "attempt"])
    return job


def owned(job):
    return type(job).objects.filter(pk=job.pk, status="claimed", lease_token=job.lease_token,
                                    lease_expires_at__gt=timezone.now())


def finish(job, status, **values):
    if status == "published":
        values["published_at"] = timezone.now()
    return owned(job).update(status=status, lease_token=None, lease_expires_at=None, **values)


def fanout(job):
    # Bounded pages and unique keys make a crash after any recipient safe.
    members = list(job.room.participants.filter(pk__gt=job.last_recipient, is_active=True).order_by("pk")[:51])
    for user in members[:50]:
        if not owned(job).exists() or generation() != job.transport_generation:
            return
        if not job.message_id or not visible_message(job.message, user):
            continue
        emit_user_event(user.pk, job.room_id, f"event:{job.event_id}:{user.pk}", "room.changed",
                        job.transport_generation, job)
    if len(members) > 50:
        finish(job, "pending", last_recipient=members[49].pk, attempt=0, available_at=timezone.now())
    else:
        finish(job, "published")


def publish(job):
    ref = job.user_event
    if ref.recipient_id != job.recipient_id:
        finish(job, "dead", safe_error="recipient_mismatch")
        return
    if ref.room_event_id:
        source = ref.room_event
        if (source.room_id != ref.room_id or not source.message_id
                or not visible_message(source.message, job.recipient)):
            finish(job, "suppressed")
            return
    if not owned(job).exists() or generation() != job.transport_generation:
        return
    async_to_sync(get_channel_layer().group_send)(
        f"inbox_{job.recipient_id}",
        {"type": "inbox_hint", "recipient_id": job.recipient_id, "cursor": ref.user_event_cursor},
    )
    finish(job, "published")


def pump(model):
    job = claim(model)
    if not job:
        return False
    try:
        if model is ChatEventOutbox:
            fanout(job)
        else:
            publish(job)
    except Exception:
        finish(job, "dead" if job.attempt >= 8 else "pending",
               available_at=timezone.now() + timedelta(seconds=min(300, 2 ** job.attempt)),
               safe_error="transport_failed")
    return True
