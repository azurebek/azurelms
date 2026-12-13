"""Body-free comparison against the old timestamp-based badge, with no writes."""
import hashlib
import json
from collections import Counter

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from messenger.models import ChatMembership, ChatRoom
from messenger.policy import active_tenure, visible_messages
from messenger.reads import unread_count


class Command(BaseCommand):
    help = "Compare unread badges for current tenures without changing history."

    def add_arguments(self, parser):
        parser.add_argument("--after", type=int, default=0)
        parser.add_argument("--limit", type=int, default=250)

    def handle(self, *args, **options):
        after, limit = options["after"], options["limit"]
        if after < 0 or not 1 <= limit <= 5000:
            raise CommandError("Expected --after >= 0 and --limit 1..5000")
        rows = list(ChatMembership.objects.filter(
            pk__gt=after, state="active",
        ).order_by("pk").values_list("pk", "room_id")[:limit + 1])
        counts, reasons = Counter(), Counter()
        old, new = hashlib.sha256(), hashlib.sha256()
        for pk, room_id in rows[:limit]:
            after = pk
            with transaction.atomic():
                room = ChatRoom.objects.select_for_update().get(pk=room_id)
                member = room.memberships.select_related("user").get(pk=pk)
                user = member.user
                tenure = active_tenure(room, user) if user.is_active else None
                if not tenure:
                    reasons["inactive"] += 1
                    continue
                state = room.user_states.filter(user=user).first()
                stamp = state.last_read_at if state else None
                messages = visible_messages(room, user).exclude(sender=user).filter(is_deleted=False)
                if not stamp:
                    reasons["missing"] += 1
                elif stamp < tenure.joined_at or stamp > timezone.now():
                    reasons["outside_tenure"] += 1
                elif messages.filter(created_at=stamp).exists():
                    reasons["equal_timestamp"] += 1
                legacy = (messages.filter(created_at__gt=stamp) if stamp else messages).count()
                current = unread_count(room, user, state)
                counts.update(checked=1, legacy=legacy, current=current, changed=int(legacy != current))
                old.update(f"{pk}:{legacy}\n".encode())
                new.update(f"{pk}:{current}\n".encode())
        return json.dumps(dict(after=after, more=len(rows) > limit, dry_run=True, counts=counts, reasons=reasons,
                               legacy_sha256=old.hexdigest(), current_sha256=new.hexdigest()), sort_keys=True)
