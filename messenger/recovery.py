"""Fenced history recovery. Hidden entries advance the scan without disclosing data."""
from .models import AIResponseRun, MessengerUserEvent
from .policy import visible_messages, active_tenure
from .protocol import CommandError, positive_id

PAGE = 100


def cursor(query, key):
    values = query.getlist(key)
    if len(values) != 1:
        raise CommandError()
    return 0 if values[0] == "0" else positive_id(values[0])


def reset():
    return {"status": "error", "code": "snapshot_required"}


def room_delta(room, user, query):
    # Caller holds the room lock, including across recipient projections.
    anchor = cursor(query, "after_event_cursor")
    ceiling = room.next_event_cursor - 1
    tenure = active_tenure(room, user) if room.kind else None
    lower = max(room.event_retention_floor, (tenure.visible_from_event_cursor or 1) - 1 if tenure else 0)
    if not lower <= anchor <= ceiling:
        return reset()
    events = room.events.filter(event_cursor__gt=anchor, event_cursor__lte=ceiling).order_by("event_cursor")
    scanned = anchor
    results = []
    from .views import _message_payload
    page = list(events[:PAGE])
    ids = [event.message_id for event in page if event.message_id]
    rows = visible_messages(room, user).select_related("sender").in_bulk(ids)
    runs = {}
    if room.room_type == "ai":
        for run in AIResponseRun.objects.filter(
            ai_message_id__in=list(rows), room=room, student=user,
        ).order_by("pk"):
            runs[run.ai_message_id] = run
    for event in page:
        if event.event_cursor != scanned + 1:
            return reset()
        if event.event_type not in {"message.created", "message.edited", "message.deleted"}:
            return {"status": "error", "code": "upgrade_required"}
        scanned = event.event_cursor
        if not event.message_id:
            continue
        row = rows.get(event.message_id)
        if row:
            row.room = room
            item = _message_payload(row, user, run=runs.get(row.pk))
            results.append(dict(item, room_id=room.pk, room_name=room.name,
                                event_type=event.event_type, event_cursor=scanned))
    if scanned == anchor and anchor < ceiling:
        return reset()
    return dict(status="success", messages=results, scanned_through_event_cursor=scanned,
                snapshot_event_cursor=ceiling, has_more=scanned < ceiling)


def message_window(room, user, query, direction):
    from .views import _message_payload
    anchor = cursor(query, direction)
    rows = visible_messages(room, user).select_related("sender")
    if anchor >= room.next_sequence or (anchor and not rows.filter(sequence=anchor).exists()):
        raise CommandError()
    if direction == "around":
        if not anchor:
            raise CommandError()
        batch = list(rows.filter(sequence__lt=anchor).order_by("-sequence")[:50])[::-1]
        batch.extend(rows.filter(sequence__gte=anchor).order_by("sequence")[:50])
    elif direction == "before_sequence":
        batch = list(rows.filter(sequence__lt=anchor).order_by("-sequence")[:PAGE])[::-1]
    else:
        batch = list(rows.filter(sequence__gt=anchor).order_by("sequence")[:PAGE])
    return dict(status="success", messages=[_message_payload(row, user) for row in batch],
                has_before=bool(batch and rows.filter(sequence__lt=batch[0].sequence).exists()),
                has_after=bool(batch and rows.filter(sequence__gt=batch[-1].sequence).exists()))


def inbox_delta(user, query, stream):
    anchor = cursor(query, "after_user_event_cursor")
    floor, ceiling = (stream.retention_floor, stream.next_user_event_cursor - 1) if stream else (0, 0)
    if not floor <= anchor <= ceiling:
        return reset()
    events = MessengerUserEvent.objects.filter(
        recipient=user, user_event_cursor__gt=anchor, user_event_cursor__lte=ceiling,
    ).order_by("user_event_cursor")
    scanned = anchor
    for seq in events.values_list("user_event_cursor", flat=True)[:PAGE]:
        if seq != scanned + 1:
            return reset()
        scanned = seq
    if scanned == anchor and scanned < ceiling:
        return reset()
    # The inbox hint contains no stale room names, actors, previews or counts.
    return dict(status="success", refresh=scanned != anchor, scanned_through_user_event_cursor=scanned,
                snapshot_user_event_cursor=ceiling, has_more=scanned < ceiling)
