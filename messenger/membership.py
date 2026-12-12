"""Eligibility and conservative conversion of pre-membership rooms.

The shadow pass never grants legacy access. Caller holds the room lock.
"""
import uuid
from dataclasses import dataclass

from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from cohorts.models import Enrollment, enrollment_active_access_q

from .models import ChatMembership, ChatMembershipTenure, ChatRoom


@dataclass(frozen=True)
class Source:
    role: str
    kind: str
    pk: int


class Ambiguous(Exception):
    """Only stable, non-sensitive reason codes are allowed."""


def eligible(room, *, only_user=None):
    if room.status not in {"active", "draft"}:
        return {}
    users = get_user_model().objects.filter(is_active=True)
    if room.kind == "ai_private":
        if users.filter(pk=room.learner_id).exists():
            return {room.learner_id: Source("owner", "account", room.learner_id)}
        return {}
    if room.kind not in {"academic_direct", "academic_group"}:
        return {}
    entries = Enrollment.objects.filter(
        enrollment_active_access_q(), student__is_active=True, cohort__course_id=room.course_id,
    ).order_by("pk")
    if room.kind == "academic_group":
        if room.cohort.course_id != room.course_id:
            return {}
        entries = entries.filter(cohort_id=room.cohort_id)
    else:
        entries = entries.filter(student_id=room.learner_id)
    if only_user and room.kind == "academic_group":
        entries = entries.filter(student_id=only_user)
    result = {}
    for user, pk in entries.values_list("student_id", "pk"):
        result.setdefault(user, Source("learner", "enrollment", pk))
    if room.kind == "academic_direct" and not result:
        return {}
    instructor = room.course.instructor_id
    if instructor and (not only_user or only_user == instructor) and users.filter(pk=instructor).exists():
        if instructor == room.learner_id:
            return {}
        result[instructor] = Source("instructor", "course", room.course_id)
    return result


def classify(room, members):
    """Never infer a course from a title, a staff flag or a username."""
    if room.kind:
        return
    others = ChatRoom.objects.exclude(pk=room.pk).filter(status__in=["active", "draft"])
    if room.room_type == "group" and room.cohort_id:
        if others.filter(room_type="group", cohort_id=room.cohort_id).exists():
            raise Ambiguous("duplicate_group")
        room.kind = "academic_group"
        room.course_id = room.cohort.course_id
    elif room.room_type == "ai" and not room.cohort_id and len(members) == 1:
        room.kind = "ai_private"
        room.learner_id = next(iter(members))
        if room.messages.exclude(sender_id=None).exclude(sender_id=room.learner_id).exists():
            raise Ambiguous("mixed_ai_history")
        topics = others.filter(room_type="ai", participants=room.learner_id)
        forms = list(room.smart_form_sessions.values_list("schema_name", flat=True))
        if forms:
            if len(forms) != 1 or topics.filter(smart_form_sessions__schema_name=forms[0]).exists():
                raise Ambiguous("ambiguous_form")
        elif not room.messages.exists():
            empty = topics.filter(messages=None, smart_form_sessions=None)
            if empty.filter(status="draft").exists() or empty.filter(pk__lt=room.pk).exists():
                raise Ambiguous("duplicate_draft")
            room.status = "draft"
    elif room.room_type == "private" and not room.cohort_id and len(members) == 2:
        pairs = set(Enrollment.objects.filter(
            enrollment_active_access_q(), student_id__in=members, cohort__course__instructor_id__in=members,
        ).values_list("student_id", "cohort__course_id", "cohort__course__instructor_id"))
        if len(pairs) != 1 or set(next(iter(pairs))[::2]) != members:
            raise Ambiguous("direct_subject")
        room.learner_id, room.course_id, instructor = pairs.pop()
        if others.filter(room_type="private", participants=instructor).filter(participants=room.learner_id).exists():
            raise Ambiguous("duplicate_direct")
        if room.messages.exclude(sender_id__in=members).exists():
            raise Ambiguous("mixed_direct_history")
        room.kind = "academic_direct"
    else:
        raise Ambiguous("unverified_subject")
    room.public_id = room.public_id or uuid.uuid4()


def reconcile_locked(room, desired, *, project=False, exact=False):
    """Maintain one open interval per pair. Never reopen a closed interval."""
    if not transaction.get_connection().in_atomic_block:
        raise RuntimeError("Membership changes require an atomic room lock")
    from .runtime import ready, Incompatible
    if not ready():
        raise Incompatible("Messenger membership paused")
    from .models import MessengerEventTransportRoute
    route = MessengerEventTransportRoute.objects.filter(pk=1).first()
    if route and route.admission_paused:
        raise Incompatible("Messenger membership paused")
    if route and route.generation > 1 and not room.history_ready:
        from .baseline import prepare_locked
        prepare_locked(room)
    exact = exact or room.history_ready
    now = timezone.now()
    existing = {m.user_id: m for m in room.memberships.select_for_update().order_by("user_id")}
    pins = dict(room.user_states.values_list("user_id", "is_pinned"))
    changed = False
    for user in sorted(existing.keys() | desired.keys()):
        source = desired.get(user)
        member = existing.get(user)
        if member and member.state in {"revoked", "suspended"}:
            continue
        if member and member.current_tenure_id:
            if source == Source(member.role, member.source_kind, member.source_id):
                continue
            tenure = member.tenures.get(pk=member.current_tenure_id, left_at=None)
            tenure.left_at, tenure.close_reason = now, "source_changed"
            if tenure.boundary_state == "final":
                tenure.visible_until_sequence = room.next_sequence - 1
                tenure.visible_until_event_cursor = room.next_event_cursor - 1
            tenure.save()
            member.current_tenure = None
            member.state = "left"
            member.state_version += 1
            member.save()
            changed = True
        if not source:
            continue
        created = member is None
        if created:
            member = ChatMembership(room=room, user_id=user, is_pinned=pins.get(user, False))
        else:
            member.state_version += 1
        member.role, member.source_kind, member.source_id = source.role, source.kind, source.pk
        member.state = "active"
        member.save()
        # Old M2M has no join time. Never infer an uninterrupted group/direct
        # tenure from an enrollment date or an old read timestamp.
        personal = created and not exact and room.kind == "ai_private"
        member.current_tenure = ChatMembershipTenure.objects.create(
            membership=member, room_snapshot=room.pk, user_snapshot=user,
            source_kind=source.kind, source_id=source.pk,
            joined_at=room.created_at if personal else now,
            join_reason="provision" if exact else "shadow",
            visible_from_sequence=room.next_sequence if exact else None,
            visible_from_event_cursor=room.next_event_cursor if exact else None,
            boundary_state="final" if exact else "provisional",
        )
        member.save(update_fields=["current_tenure"])
        changed = True
    if project:
        active = set(room.memberships.filter(state="active").values_list("user_id", flat=True))
        room.participants.set(active)
    if changed:
        room.access_version += 1
        room.save(update_fields=["access_version", "updated_at"])
    return changed


@transaction.atomic
def shadow_room(pk, *, apply=False):
    room = ChatRoom.objects.select_for_update().get(pk=pk)
    participants = set(room.participants.values_list("pk", flat=True))
    legacy = not room.kind
    classify(room, participants)
    expected = eligible(room)
    admitted = {user: source for user, source in expected.items() if user in participants}
    if apply:
        if legacy:
            room.save(update_fields=["kind", "course", "learner", "public_id", "status"])
        reconcile_locked(room, admitted)
    return len(participants - expected.keys()), len(expected.keys() - participants)
