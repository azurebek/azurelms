import json
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from messenger.baseline import prepare_locked, validate_actors
from messenger.history import HistoryConflict, baseline_locked
from messenger.models import ChatRoom


class Command(BaseCommand):
    help = "Establish history under a room lock. Drain old writers before applying."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true")
        parser.add_argument("--after", type=int, default=0)
        parser.add_argument("--limit", type=int, default=100)

    def handle(self, *args, **options):
        after, limit = options["after"], options["limit"]
        if after < 0 or not 1 <= limit <= 5000:
            raise CommandError("Expected --after >= 0 and --limit 1..5000")
        keys = list(ChatRoom.objects.filter(pk__gt=after).order_by("pk").values_list("pk", flat=True)[:limit+1])
        quarantine, report = {}, {}
        for pk in keys[:limit]:
            after = pk
            try:
                with transaction.atomic():
                    room = ChatRoom.objects.select_for_update().get(pk=pk)
                    if not room.public_id or not room.kind:
                        raise HistoryConflict("membership_review")
                    validate_actors(room)
                    if options["apply"]:
                        prepare_locked(room)
                    report[pk] = baseline_locked(room)
            except HistoryConflict as error:
                quarantine[pk] = str(error)
        return json.dumps(dict(dry_run=not options["apply"], after=after, more=len(keys) > limit,
                               results=report, quarantine=quarantine), sort_keys=True)
