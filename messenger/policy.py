"""One source of room admission and history visibility for HTTP, sockets and jobs."""
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import F, Q

from cohorts.models import Cohort, Enrollment, enrollment_active_access_q

from .membership import Source, eligible, reconcile_locked
from .models import ChatRoom


def active_tenure(room, user):
    member = room.memberships.select_related("current_tenure").filter(
        user_id=user.pk, state="active", current_tenure__left_at=None,
        current_tenure__membership_id=F("pk"), current_tenure__room_snapshot=room.pk,
        current_tenure__user_snapshot=user.pk,
    ).first()
    if not member:
        return None
    if room.kind == "academic_direct" and room.course.instructor_id == room.learner_id:
        return None
    if room.kind == "support":
        return member.current_tenure if member.source_kind == "explicit" else None
    if Source(member.role, member.source_kind, member.source_id) != eligible(room, only_user=user.pk).get(user.pk):
        return None
    return member.current_tenure


def visible_messages(room, user):
    qs = room.messages.all()
    if not room.kind:
        return qs  # pre-cutover compatibility, caller checks legacy admission
    tenure = active_tenure(room, user)
    if not tenure:
        return qs.none()
    if tenure.visible_from_sequence is not None:
        return qs.filter(sequence__gte=tenure.visible_from_sequence)
    return qs.filter(created_at__gt=tenure.joined_at)


def visible_message(message, user):
    from .access import user_can_access_room
    return user_can_access_room(user, message.room) and visible_messages(message.room, user).filter(pk=message.pk).exists()


@transaction.atomic
def sync_course_rooms(course_id):
    for room in ChatRoom.objects.select_for_update().filter(
        course_id=course_id, kind__in=["academic_direct", "academic_group"],
    ).order_by("pk"):
        reconcile_locked(room, eligible(room), project=True)


@transaction.atomic
def sync_academic(student):
    active = Enrollment.objects.filter(
        enrollment_active_access_q(), student_id=student.pk, student__is_active=True,
    ).values_list("cohort_id", flat=True)
    cohorts = Cohort.objects.filter(pk__in=active).order_by("pk")
    for cohort in cohorts:
        group = ChatRoom.objects.select_for_update().filter(
            cohort=cohort, room_type="group", status="active",
        ).order_by("pk").first()
        if not group:
            ChatRoom.objects.get_or_create(
                cohort=cohort, room_type="group", kind="academic_group",
                course_id=cohort.course_id, status="active",
                defaults={"name": f"{cohort.name} - Muloqot Guruhi"},
            )
        elif not group.kind and group.public_id and not group.messages.exists():
            group.kind, group.course_id = "academic_group", cohort.course_id
            group.save(update_fields=["kind", "course"])
        ChatRoom.objects.get_or_create(
            room_type="private", learner_id=student.pk, course_id=cohort.course_id,
            kind="academic_direct", status="active",
            defaults={"name": f"{cohort.course.title} · {student.username}"[:200]},
        )
    targets = ChatRoom.objects.filter(
        Q(kind="academic_direct", learner_id=student.pk)
        | Q(kind="academic_group", cohort_id__in=active)
        | Q(kind="academic_group", memberships__user_id=student.pk),
    ).values_list("pk", flat=True)
    for room in ChatRoom.objects.select_for_update().filter(pk__in=targets).order_by("pk"):
        reconcile_locked(room, eligible(room), project=True)


@transaction.atomic
def ai_draft(user, title):
    owner = get_user_model().objects.select_for_update().get(pk=user.pk, is_active=True)
    rooms = ChatRoom.objects.filter(kind="ai_private", learner=owner, status="draft")
    rooms.filter(Q(messages__isnull=False) | Q(smart_form_sessions__isnull=False)).update(status="active")
    room, _ = rooms.get_or_create(
        learner=owner, kind="ai_private", status="draft", room_type="ai", defaults={"name": title},
    )
    reconcile_locked(room, eligible(room), project=True)
    return room


@transaction.atomic
def private_topic(user, name, *, source=None):
    owner = get_user_model().objects.select_for_update().get(pk=user.pk, is_active=True)
    if source:
        existing = ChatRoom.objects.filter(
            kind="ai_private", learner=owner, status="active", source_key=source,
        ).first()
        if existing:
            return existing
    room = ChatRoom.objects.create(room_type="ai", kind="ai_private", learner=owner,
                                    name=name, source_key=source)
    reconcile_locked(room, eligible(room), project=True)
    return room


def may_generate(room_id, user_id, prompt_id=None):
    from .access import user_can_access_room
    room = ChatRoom.objects.filter(pk=room_id, room_type="ai").first()
    actor = get_user_model().objects.filter(pk=user_id, is_active=True).first()
    if not room or not actor or not user_can_access_room(actor, room):
        return False
    if room.participants.exclude(pk=actor.pk).exists():
        return False
    return not prompt_id or visible_messages(room, actor).filter(
        pk=prompt_id, sender=actor, is_deleted=False, is_ai_response=False,
    ).exists()
