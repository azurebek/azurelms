"""Catch up each room under the writer's lock, once, before its first append."""
from django.db.models import Max

from .history import HistoryConflict, baseline_locked
from .models import ChatMembershipTenure


def validate_actors(room):
    if not room.kind:
        return
    ambiguous = room.messages.filter(sequence__isnull=True)
    if (ambiguous.filter(is_ai_response=True, sender__isnull=False).exists()
            or ambiguous.filter(is_ai_response=False, sender__isnull=True).exists()):
        raise HistoryConflict("ambiguous_legacy_actor")


def prepare_locked(room):
    if room.history_ready:
        return
    validate_actors(room)
    baseline_locked(room, apply=True)
    if room.next_event_cursor != 1:
        raise HistoryConflict("event_stream_already_started")
    tenures = ChatMembershipTenure.objects.select_for_update().filter(
        membership__room=room, boundary_state="provisional",
    )
    for tenure in tenures:
        if tenure.visible_from_sequence is not None or tenure.visible_until_sequence is not None:
            raise HistoryConflict("partial_boundary")
        tenure.visible_from_sequence = 1 + room.messages.filter(created_at__lte=tenure.joined_at).count()
        tenure.visible_from_event_cursor = 1
        if tenure.left_at:
            tenure.visible_until_sequence = room.messages.filter(created_at__lt=tenure.left_at).count()
            tenure.visible_until_event_cursor = 0
        else:
            state = room.user_states.filter(user_id=tenure.user_snapshot).first()
            if state and state.last_read_at:
                from django.utils import timezone
                if tenure.joined_at <= state.last_read_at <= timezone.now():
                    tenure.last_read_sequence = room.messages.filter(
                        sequence__gte=tenure.visible_from_sequence, created_at__lt=state.last_read_at,
                    ).aggregate(top=Max("sequence"))["top"] or 0
        tenure.boundary_state = "final"
        tenure.save()
    room.history_ready = True
    room.save(update_fields=["history_ready"])
