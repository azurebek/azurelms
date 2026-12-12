import json
from io import StringIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from cohorts.models import Cohort, Enrollment
from courses.models import Course
from .membership import eligible, reconcile_locked, shadow_room
from .models import ChatMembership, ChatMembershipTenure, ChatRoom, ChatRoomUserState, Message, SmartFormSession


class MembershipTests(TestCase):
    def setUp(self):
        self.actor, self.teacher, self.other = [
            get_user_model().objects.create_user(f"member{i}", email=f"m{i}@example.test", is_staff=bool(i))
            for i in range(3)
        ]

    def make(self, kind="ai", *others):
        room = ChatRoom.objects.create(room_type=kind)
        room.participants.add(self.actor, *others)
        return room

    def report(self, *args):
        out = StringIO()
        call_command("backfill_messenger_memberships", *args, stdout=out)
        return json.loads(out.getvalue())

    def test_restartable_idempotent_without_watermark_or_legacy_changes(self):
        first, second = self.make(), self.make()
        Message.objects.bulk_create([Message(room=x, text="secret", sender=self.actor, is_read=True)
                                     for x in [second, first]])
        ChatRoomUserState.objects.create(room=first, user=self.actor, is_pinned=True, last_read_at=timezone.now())
        preview = self.report()
        self.assertFalse(ChatMembership.objects.exists())
        self.assertEqual(preview["counts"]["global_read_flags"], 2)
        result = self.report("--apply", "--limit", "1")
        self.assertTrue(result["more"])
        self.assertEqual(result["after"], first.pk)
        with patch.object(ChatMembershipTenure.objects, "create", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                shadow_room(second.pk, apply=True)
        second.refresh_from_db()
        self.assertIsNone(second.kind)
        self.assertFalse(second.memberships.exists())
        self.report("--apply", "--after", str(first.pk))
        self.assertEqual(preview["inventory_sha256"], self.report("--apply")["inventory_sha256"])
        self.assertEqual(ChatMembershipTenure.objects.count(), 2)
        member = first.memberships.get()
        self.assertTrue(member.is_pinned)
        self.assertEqual(member.current_tenure.last_read_sequence, 0)
        self.assertEqual(member.current_tenure.joined_at, first.created_at)
        self.assertEqual(ChatRoomUserState.objects.count(), 1)

    def test_collisions_and_unknown_subjects_stay_unclassified(self):
        draft, duplicate = self.make(), self.make()
        shared = self.make("ai", self.other)
        direct = self.make("private", self.other)
        forms = [self.make() for _ in range(2)]
        for room in forms:
            SmartFormSession.objects.create(chat_room=room, schema_name="example")
        report = self.report("--apply")
        self.assertEqual(set(map(int, report["quarantine"])),
                         {room.pk for room in [duplicate, shared, direct, *forms]})
        self.assertEqual(ChatRoom.objects.get(status="draft"), draft)
        self.assertEqual(ChatRoom.objects.filter(kind=None).count(), 5)

    def test_source_changes_close_previous_interval_and_never_grant_in_shadow(self):
        course = Course.objects.create(instructor=self.teacher, title="Example", level="beginner")
        cohort = Cohort.objects.create(course=course, name="A", start_date=timezone.localdate())
        enrollment, = Enrollment.objects.bulk_create([Enrollment(cohort=cohort, student=self.actor, status="active")])
        room = ChatRoom.objects.get(cohort=cohort)
        room.participants.add(self.actor)
        self.assertEqual(shadow_room(room.pk, apply=True), (0, 1))
        self.assertFalse(room.participants.filter(pk=self.teacher.pk).exists())
        self.assertFalse(room.memberships.filter(user=self.teacher).exists())
        room.refresh_from_db()
        reconcile_locked(room, eligible(room), project=True)
        self.assertTrue(room.participants.filter(pk=self.teacher.pk).exists())
        Course.objects.filter(pk=course.pk).update(instructor=self.other)
        room.refresh_from_db()
        reconcile_locked(room, eligible(room), project=True)
        self.assertFalse(room.participants.filter(pk=self.teacher.pk).exists())
        self.assertTrue(room.participants.filter(pk=self.other.pk).exists())
        for status in ["frozen", "active"]:
            enrollment.status = status
            enrollment.save()
            room.refresh_from_db()
            reconcile_locked(room, eligible(room), project=True)
        member = room.memberships.get(user=self.actor)
        self.assertEqual(member.tenures.count(), 2)
        self.assertEqual(member.tenures.filter(left_at=None).count(), 1)

    def test_direct_mapping_requires_exact_pair_and_course(self):
        course = Course.objects.create(instructor=self.teacher, title="Test", level="beginner")
        cohort = Cohort.objects.create(course=course, name="B", start_date=timezone.localdate())
        Enrollment.objects.bulk_create([Enrollment(cohort=cohort, student=self.actor, status="active")])
        direct = self.make("private", self.teacher)
        wrong = self.make("private", self.other)
        result = self.report("--apply")
        self.assertIn(str(wrong.pk), result["quarantine"])
        direct.refresh_from_db()
        self.assertEqual((direct.kind, direct.learner_id, direct.course_id),
                         ("academic_direct", self.actor.pk, course.pk))
        self.assertEqual(set(direct.memberships.values_list("role", flat=True)), {"instructor", "learner"})
        self.assertFalse(wrong.memberships.exists())

    def test_closed_gap_changes_both_boundaries_and_projects_atomically(self):
        room = self.make()
        room.kind, room.learner = "ai_private", self.actor
        room.save()
        reconcile_locked(room, eligible(room), exact=True, project=True)
        first = room.memberships.get().current_tenure
        room.next_sequence, room.next_event_cursor = 3, 5
        reconcile_locked(room, {}, exact=True, project=True)
        first.refresh_from_db()
        self.assertEqual((first.visible_until_sequence, first.visible_until_event_cursor), (2, 4))
        self.assertFalse(room.participants.exists())
        room.next_sequence, room.next_event_cursor = 7, 10
        reconcile_locked(room, eligible(room), exact=True, project=True)
        second = room.memberships.get().current_tenure
        self.assertEqual((second.visible_from_sequence, second.visible_from_event_cursor), (7, 10))
        self.assertNotEqual(first.pk, second.pk)
