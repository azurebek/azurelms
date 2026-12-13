"""Deterministic per-room history baseline. Caller must exclude legacy writers."""
import hashlib
import uuid

from django.db import transaction

from .models import Message


class HistoryConflict(Exception):
    pass


def baseline_locked(room, *, apply=False):
    if apply and not (transaction.get_connection().in_atomic_block and room.public_id):
        raise HistoryConflict("missing_room_identity")
    ordered = room.messages.only(
        "id", "public_id", "sequence", "sender_id", "created_at", "is_ai_response", "attachment",
        "client_message_id", "idempotency_origin", "operation_receipt_id", "client_payload_hash",
    ).order_by(*(("sequence", "pk") if room.history_ready else ("created_at", "pk")))
    fields = ["public_id", "sequence", "client_message_id", "client_payload_hash", "hash_version",
              "kind", "idempotency_origin"]
    digest = hashlib.sha256()
    changes = []
    last = None
    count = missing = 0
    for count, row in enumerate(ordered.iterator(chunk_size=500), 1):
        last = row
        digest.update(f"{room.pk}:{count}:{row.pk}\n".encode())
        if row.sequence is not None:
            if row.sequence != count:
                raise HistoryConflict("order_conflict")
            if row.idempotency_origin == "legacy_backfilled":
                marker = f"legacy:{row.public_id}"
                if row.client_message_id != marker or row.client_payload_hash != hashlib.sha256(marker.encode()).hexdigest():
                    raise HistoryConflict("marker_conflict")
            continue
        if row.client_message_id or row.operation_receipt_id or row.idempotency_origin:
            raise HistoryConflict("partial_identity")
        missing += 1
        if not apply:
            continue
        row.public_id = row.public_id or uuid.uuid4()
        row.sequence = count
        row.client_message_id = f"legacy:{row.public_id}"
        row.client_payload_hash = hashlib.sha256(row.client_message_id.encode()).hexdigest()
        row.hash_version = "legacy.marker.v1"
        row.kind = ("ai" if row.is_ai_response else "attachment" if row.attachment
                    else "system" if row.sender_id is None else "text")
        row.idempotency_origin = "legacy_backfilled"
        changes.append(row)
        if len(changes) == 500:
            Message.objects.bulk_update(changes, fields)
            changes.clear()
    if apply:
        if changes:
            Message.objects.bulk_update(changes, fields)
        if room.next_sequence > count + 1:
            raise HistoryConflict("sequence_regression")
        if missing or room.next_sequence != count + 1 or room.last_message_id != getattr(last, "pk", None):
            room.next_sequence = count + 1
            room.last_message = last
            room.last_activity_at = last.created_at if last else None
            room.save(update_fields=["next_sequence", "last_message", "last_activity_at"])
    return dict(total=count, missing=missing, order_sha256=digest.hexdigest())
