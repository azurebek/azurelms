import json
from collections import Counter
from hashlib import sha256

from django.core.management.base import BaseCommand, CommandError

from messenger.membership import Ambiguous, shadow_room
from messenger.models import ChatRoom, ChatRoomUserState, Message


class Command(BaseCommand):
    help = "Compare membership projections, optionally write shadow rows. No legacy access changes."

    def add_arguments(self, parser):
        mode = parser.add_mutually_exclusive_group()
        mode.add_argument("--apply", action="store_true")
        mode.add_argument("--dry-run", action="store_true")
        parser.add_argument("--after", type=int, default=0)
        parser.add_argument("--limit", type=int, default=250)

    def handle(self, *args, **options):
        after, limit = options["after"], options["limit"]
        if after < 0 or not 1 <= limit <= 5000:
            raise CommandError("Expected --after >= 0 and --limit 1..5000")
        rooms = list(ChatRoom.objects.filter(pk__gt=after).order_by("pk").values_list("pk", flat=True)[:limit+1])
        quarantine = {}
        counts = Counter()
        digest = sha256()
        for pk in rooms[:limit]:
            try:
                extra, missing = shadow_room(pk, apply=options["apply"])
            except Ambiguous as exc:
                quarantine[pk] = str(exc)
            else:
                counts["legacy_only"] += extra
                counts["source_only"] += missing
                counts["classified"] += 1
            after = pk
        batch = rooms[:limit]
        states = ChatRoomUserState.objects.filter(room_id__in=batch).order_by("pk")
        for pk, read in states.values_list("pk", "last_read_at").iterator():
            counts["legacy_states"] += 1
            digest.update(f"s:{pk}:{read}\n".encode())
        flags = Message.objects.filter(room_id__in=batch, is_read=True).order_by("pk")
        for pk in flags.values_list("pk", flat=True).iterator():
            counts["global_read_flags"] += 1
            digest.update(f"m:{pk}\n".encode())
        return json.dumps(dict(
            dry_run=not options["apply"], after=after, more=len(rooms) > limit,
            counts=counts, quarantine=quarantine, inventory_sha256=digest.hexdigest(),
        ), sort_keys=True)
