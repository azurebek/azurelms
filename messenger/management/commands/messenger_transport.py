from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from messenger.membership import eligible
from messenger.models import (
    ChatEventDelivery, ChatEventOutbox, ChatRoom, MessengerCutoverReceipt,
    MessengerEventTransportRoute, MessengerRuntimeInstanceLease,
)
from messenger.runtime import EPOCHS, manifest, ready, verify_release


def validate_replicas(now):
    sha = verify_release()
    leases = MessengerRuntimeInstanceLease.objects.filter(lease_expires_at__gt=now)
    required = {"events"} if settings.IS_LOCAL else {"events", "web", "worker", "beat", "telegram"}
    for lease in leases:
        if (lease.release_sha != sha or lease.manifest_hash != manifest()
                or any(getattr(lease, f"supported_{key}_epoch") < epoch for key, epoch in EPOCHS.items())):
            raise CommandError("Incompatible Messenger process")
        required.discard(lease.role)
    if required:
        raise CommandError("Missing Messenger heartbeat")


def validate_rooms():
    total = messages = 0
    for room in ChatRoom.objects.select_for_update().filter(status__in=["active", "draft"]).order_by("pk"):
        if not room.kind or not room.public_id or not room.history_ready:
            raise CommandError(f"Room {room.pk} needs history review")
        active = set(room.memberships.filter(state="active", current_tenure__boundary_state="final",
                                             current_tenure__left_at=None).values_list("user_id", flat=True))
        if active != set(room.participants.values_list("pk", flat=True)) or active != set(eligible(room)):
            raise CommandError(f"Room {room.pk} needs access review")
        from messenger.models import ChatMembershipTenure
        if ChatMembershipTenure.objects.filter(membership__room=room).exclude(boundary_state="final").exists():
            raise CommandError(f"Room {room.pk} has provisional boundaries")
        count = room.messages.count()
        if (room.messages.filter(sequence=None).exists()
                or room.messages.exclude(idempotency_origin="legacy_backfilled").filter(operation_receipt=None).exists()
                or room.messages.filter(sequence__gt=count).exists()
                or room.events.filter(event_cursor__gte=room.next_event_cursor).exists()
                or room.next_sequence != count + 1
                or room.next_event_cursor != room.events.count() + 1):
            raise CommandError(f"Room {room.pk} has incomplete sequence")
        messages += count
        total += 1
    return total, messages


class Command(BaseCommand):
    help = "Pause, switch the Messenger event generation, then resume explicitly."

    def add_arguments(self, parser):
        parser.add_argument("action", choices=["pause", "v2", "compatibility", "resume"])

    @transaction.atomic
    def handle(self, *args, **options):
        now = timezone.now()
        action = options["action"]
        route, _ = MessengerEventTransportRoute.objects.select_for_update().get_or_create(pk=1)
        if not ready():
            raise CommandError("Incompatible runtime")
        if action == "pause":
            route.admission_paused = True
        elif action == "resume":
            if route.mode == "v2":
                validate_replicas(now)
            route.admission_paused = False
        elif action != route.mode:
            if not route.admission_paused:
                raise CommandError("Pause admission and drain old writers first")
            if action == "v2":
                validate_replicas(now)
            for model in (ChatEventOutbox, ChatEventDelivery):
                jobs = model.objects.filter(transport_generation=route.generation)
                if jobs.filter(status="claimed", lease_expires_at__gt=now).exists():
                    raise CommandError("Wait for claims to drain")
                jobs.filter(status__in=["claimed", "pending", "compatibility_only"]).update(
                    status="suppressed", lease_token=None, lease_expires_at=None,
                )
            rooms, messages = validate_rooms() if action == "v2" else (0, 0)
            route.mode, route.generation = action, route.generation + 1
            MessengerCutoverReceipt.objects.create(
                generation=route.generation, mode=action, manifest_hash=manifest(), release_sha=verify_release(),
                rooms=rooms, messages=messages, **{f"min_{key}_epoch": value for key, value in EPOCHS.items()},
            )
        route.save()
        return f"{route.mode} generation={route.generation} paused={route.admission_paused}"
