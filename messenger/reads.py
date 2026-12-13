"""Monotone progress for the active membership only."""
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction
from django.db.models import Max
from django.utils import timezone

from .access import user_can_access_room
from .baseline import prepare_locked
from .delivery import emit_user_event, generation
from .models import ChatRoom, ChatRoomUserState, ChatMembershipTenure, MessengerEventTransportRoute
from .policy import active_tenure, visible_messages
from .writer import Rejected


def unread_count(room, user, state):
    messages = visible_messages(room, user).filter(is_deleted=False).exclude(sender=user)
    tenure = active_tenure(room, user) if room.kind else None
    if tenure and tenure.boundary_state == "final":
        messages = messages.filter(sequence__gt=tenure.last_read_sequence)
    elif not tenure and state and state.last_read_sequence:
        messages = messages.filter(sequence__gt=state.last_read_sequence)
    elif (state and state.last_read_at
          and (tenure.joined_at if tenure else room.created_at) <= state.last_read_at <= timezone.now()):
        # Equal timestamps do not prove all messages with the same time were seen.
        messages = messages.filter(created_at__gte=state.last_read_at)
    return messages.count()


def refresh_hint(user_id):
    async_to_sync(get_channel_layer().group_send)(
        f"inbox_{user_id}", {"type": "inbox_hint", "recipient_id": user_id, "cursor": 0},
    )


@transaction.atomic
def advance(user, room_id, *, message_id=None, sequence=None):
    room = ChatRoom.objects.select_for_update().filter(pk=room_id).first()
    if not room or not user_can_access_room(user, room):
        raise Rejected("access_revoked")
    from .runtime import ready
    from .history import HistoryConflict
    if not ready() or MessengerEventTransportRoute.objects.filter(pk=1, admission_paused=True).exists():
        raise Rejected("temporary_transport_failure", 1000)
    try:
        prepare_locked(room)
    except HistoryConflict:
        raise Rejected("temporary_transport_failure", 1000) from None
    query = {"pk": message_id} if message_id else {"sequence": sequence}
    anchor = visible_messages(room, user).filter(**query).only("sequence", "created_at").first()
    if not anchor or not anchor.sequence or anchor.sequence >= room.next_sequence:
        raise Rejected("access_revoked")
    tenure = active_tenure(room, user) if room.kind else None
    if tenure:
        tenure = ChatMembershipTenure.objects.select_for_update().filter(
            pk=tenure.pk, left_at=None, boundary_state="final",
        ).first()
    if room.kind and not tenure:
        raise Rejected("access_revoked")
    state, _ = ChatRoomUserState.objects.select_for_update().get_or_create(room=room, user=user)
    current = tenure.last_read_sequence if tenure else state.last_read_sequence
    if not tenure and not current and state.last_read_at and room.created_at <= state.last_read_at <= timezone.now():
        current = room.messages.filter(created_at__lt=state.last_read_at).aggregate(top=Max("sequence"))["top"] or 0
    if anchor.sequence > current:
        current = anchor.sequence
        if tenure:
            tenure.last_read_sequence = current
            tenure.save(update_fields=["last_read_sequence"])
        state.last_read_sequence = current
        state.last_read_at = anchor.created_at
        state.save(update_fields=["last_read_sequence", "last_read_at", "updated_at"])
        active = generation()
        if active:
            key = f"read:{room.pk}:{user.pk}:{tenure.pk if tenure else 0}:{current}"
            emit_user_event(user.pk, room.pk, key, "read.changed", active)
        else:
            transaction.on_commit(lambda: refresh_hint(user.pk), robust=True)
    return {"status": "success", "room_id": room.pk, "last_read_sequence": current,
            "unread_count": unread_count(room, user, state)}
