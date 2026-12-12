import json
from hashlib import sha256

from django.core.management.base import BaseCommand, CommandError

from messenger.history import HistoryConflict, baseline_locked
from messenger.models import ChatRoom


class Command(BaseCommand):
    help = "Read-only ordering rehearsal. Run on a consistent copy for comparison."

    def add_arguments(self, parser):
        parser.add_argument("--after", type=int, default=0)
        parser.add_argument("--limit", type=int, default=250)

    def handle(self, *args, **options):
        after, limit = options["after"], options["limit"]
        if after < 0 or not 1 <= limit <= 5000:
            raise CommandError("Expected --after >= 0 and --limit 1..5000")
        rooms = list(ChatRoom.objects.filter(pk__gt=after).order_by("pk")[:limit+1])
        digest = sha256()
        counts = {"total": 0, "missing": 0}
        quarantine = {}
        for room in rooms[:limit]:
            after = room.pk
            try:
                sample = baseline_locked(room)
            except HistoryConflict as error:
                quarantine[room.pk] = str(error)
                continue
            for metric in counts:
                counts[metric] += sample[metric]
            digest.update(f"{room.pk}:{sample['order_sha256']}\n".encode())
        return json.dumps(dict(dry_run=True, after=after, more=len(rooms) > limit, counts=counts,
                               quarantine=quarantine, batch_sha256=digest.hexdigest()), sort_keys=True)
