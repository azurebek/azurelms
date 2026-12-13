"""Read-only order, membership and integrity rehearsal. Never serialize user content."""
from collections import Counter, defaultdict
from datetime import timedelta
from hashlib import sha256
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db.models import Exists, F, OuterRef, Q
from django.utils import timezone

from cohorts.models import Enrollment, enrollment_active_access_q
from .models import AIResponseRun, ChatRoom, ChatRoomUserState, Message, SmartFormSession


class Findings:
    def __init__(self):
        self.counts = Counter()
        self.samples = defaultdict(list)

    def add(self, code, pk=None):
        self.counts[code] += 1
        if pk is not None and len(self.samples[code]) < 25:
            self.samples[code].append(pk)

    def export(self):
        return {key: {"count": self.counts[key], "sample_ids": self.samples[key]}
                for key in sorted(self.counts)}


def audit_rooms(findings):
    # No message text or user profiles. Membership maps grow with enrollment,
    # independent of the number and size of messages in a room.
    expected = defaultdict(set)
    courses = defaultdict(dict)
    for cohort, learner, course, instructor in Enrollment.objects.filter(
        enrollment_active_access_q(), student__is_active=True,
    ).order_by("pk").values_list("cohort_id", "student_id", "cohort__course_id",
                                 "cohort__course__instructor_id").iterator():
        expected[cohort].add(learner)
        if instructor:
            expected[cohort].add(instructor)
        courses[learner][course] = instructor

    superusers = set(get_user_model().objects.filter(is_superuser=True).values_list("pk", flat=True))
    participants = defaultdict(set)
    through = ChatRoom.participants.through
    user_key = through._meta.get_field(ChatRoom.participants.field.m2m_reverse_field_name()).attname
    for room, user in through.objects.order_by("pk").values_list("chatroom_id", user_key).iterator():
        participants[room].add(user)

    seen = {}
    forms = defaultdict(set)
    for room, schema in SmartFormSession.objects.order_by("pk").values_list("chat_room_id", "schema_name").iterator():
        if schema in forms[room]:
            findings.add("form_source_collision", room)
        forms[room].add(schema)

    rooms = ChatRoom.objects.annotate(nonempty=Exists(Message.objects.filter(room=OuterRef("pk"))))
    room_count = 0
    for pk, kind, cohort, nonempty in rooms.order_by("pk").values_list(
        "id", "room_type", "cohort_id", "nonempty",
    ).iterator():
        room_count += 1
        members = participants[pk]
        keys = []
        if kind == "group":
            if not cohort:
                findings.add("group_missing_cohort", pk)
                continue
            keys = [("group", cohort)]
            if members - expected[cohort]:
                findings.add("group_extra_member", pk)
            if expected[cohort] - members:
                findings.add("group_missing_member", pk)
        elif kind in ("private", "ai"):
            if cohort:
                findings.add("unexpected_cohort", pk)
            if kind == "ai":
                if len(members) != 1:
                    findings.add("ai_owner_ambiguous", pk)
                    continue
                owner = next(iter(members))
                keys = [("form", owner, name) for name in sorted(forms[pk])]
                if not nonempty and not keys:
                    keys = [("empty_draft", owner)]
            else:
                if members & superusers:
                    findings.add("direct_superuser_review", pk)
                learners = [member for member in members if courses.get(member)]
                if len(learners) != 1 or len(courses[learners[0]]) != 1:
                    findings.add("direct_subject_ambiguous", pk)
                    continue
                learner = learners[0]
                course, instructor = next(iter(courses[learner].items()))
                if not instructor or instructor == learner or members != {learner, instructor}:
                    findings.add("direct_tutor_mismatch", pk)
                keys = [("direct", learner, course)]
        else:
            findings.add("invalid_kind", pk)
        for key in keys:
            if key in seen:
                findings.add(f"duplicate_{key[0]}", pk)
            else:
                seen[key] = pk

    for cohort in sorted(expected):
        if ("group", cohort) not in seen:
            findings.add("missing_group_for_cohort", cohort)
    states = ChatRoomUserState.objects.order_by("pk").values_list(
        "id", "room_id", "user_id", "last_read_at", "room__created_at",
    )
    now = timezone.now()
    for pk, room, user, read, created in states.iterator():
        if user not in participants[room]:
            findings.add("state_without_member", pk)
        if read and not created <= read <= now:
            findings.add("invalid_read_time", pk)
    return room_count


def audit_attachments(findings):
    root = Path(settings.PRIVATE_MEDIA_ROOT).resolve()
    folder = root / "messenger/attachments"
    references = set()
    files = Message.objects.exclude(attachment="").exclude(attachment__isnull=True)
    for pk, name, size in files.order_by("pk").values_list("pk", "attachment", "attachment_size").iterator():
        try:
            target = (root / name).resolve()
            if not target.is_relative_to(folder):
                findings.add("attachment_outside_scope", pk)
                continue
            references.add(target)
            if not target.is_file():
                findings.add("attachment_missing", pk)
            elif not size or target.stat().st_size != size:
                findings.add("attachment_size_mismatch", pk)
        except (ValueError, OSError, RuntimeError):
            findings.add("attachment_unavailable", pk)
    if folder.resolve() == folder and folder.is_dir():
        for path in folder.rglob("*"):
            if not path.is_symlink() and path.is_file() and path not in references:
                findings.add("attachment_orphan")
    metadata_only = Message.objects.filter(Q(attachment="") | Q(attachment__isnull=True)).filter(
        ~Q(attachment_name="") | Q(attachment_size__gt=0) | ~Q(attachment_content_type="")
    )
    for pk in metadata_only.order_by("pk").values_list("pk", flat=True).iterator():
        findings.add("attachment_kind_mismatch", pk)
    return files.count()


def audit_messenger():
    findings = Findings()
    rooms = audit_rooms(findings)
    files = audit_attachments(findings)
    broken = AIResponseRun.objects.filter(
        ~Q(user_message__room_id=F("room_id")) | ~Q(user_message__sender_id=F("student_id")) |
        Q(user_message__is_ai_response=True) |
        (Q(ai_message__isnull=False) & (~Q(ai_message__room_id=F("room_id")) | Q(ai_message__is_ai_response=False)))
    )
    for pk in broken.order_by("pk").values_list("pk", flat=True).iterator():
        findings.add("run_message_mismatch", pk)
    stalled = AIResponseRun.objects.filter(status__in=["pending", "running"],
                                           updated_at__lt=timezone.now()-timedelta(hours=1))
    for pk in stalled.order_by("pk").values_list("pk", flat=True).iterator():
        findings.add("run_stalled", pk)

    shared = Message.objects.filter(is_ai_response=True).exclude(room__room_type="ai")
    for pk in shared.order_by("pk").values_list("pk", flat=True).iterator():
        findings.add("shared_ai_history_review", pk)
    digest = sha256()
    previous, sequence, count, global_read = None, 0, 0, 0
    rows = Message.objects.order_by("room_id", "created_at", "pk").values_list(
        "room_id", "pk", "is_read", "sender_id", "is_ai_response",
    )
    for room, pk, read, sender, ai in rows.iterator(chunk_size=500):
        if previous != room:
            previous, sequence = room, 0
        sequence += 1
        count += 1
        global_read += int(read)
        if (not sender and not ai) or (sender and ai):
            findings.add("message_actor_review", pk)
        digest.update(f"{room}:{sequence}:{pk}\n".encode("ascii"))
    return {
        "dry_run": True, "rooms": rooms, "messages": count, "attachments": files,
        "legacy_global_read": global_read, "order_sha256": digest.hexdigest(),
        "findings": findings.export(),
    }
