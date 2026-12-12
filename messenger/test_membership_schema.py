import uuid
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest import skipUnless

from django.contrib.auth import get_user_model
from django.db import IntegrityError, connection, connections, transaction
from django.db.models.deletion import ProtectedError
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from cohorts.models import Cohort
from courses.models import Course
from .models import ChatRoom, ChatMembership, ChatMembershipTenure, MessengerRuntimeInstanceLease


class SchemaTests(TestCase):
    def setUp(self):
        self.actor = get_user_model().objects.create_user("schema", email="schema@example.test")
        self.course = Course.objects.create(title="Schema", level="beginner")
        self.room = ChatRoom.objects.create(room_type="ai", kind="ai_private", learner=self.actor)

    def rejects(self, model, **values):
        with self.assertRaises(IntegrityError), transaction.atomic():
            model.objects.create(**values)

    def test_legacy_and_typed_room_constraints(self):
        old = ChatRoom.objects.create(room_type="private")
        self.assertNotEqual(old.public_id, self.room.public_id)
        self.rejects(ChatRoom, room_type="private", public_id=old.public_id)
        self.rejects(ChatRoom, room_type="group", kind="academic_group", course=self.course)
        self.rejects(ChatRoom, room_type="private", kind="academic_direct", learner=self.actor)
        self.rejects(ChatRoom, room_type="ai", kind="ai_private")
        direct = dict(room_type="private", kind="academic_direct", learner=self.actor, course=self.course)
        ChatRoom.objects.create(**direct)
        self.rejects(ChatRoom, **direct)
        self.rejects(ChatRoom, **direct, status="draft")
        ai = dict(room_type="ai", kind="ai_private", learner=self.actor)
        ChatRoom.objects.create(**ai)
        ChatRoom.objects.create(**ai, status="draft")
        self.rejects(ChatRoom, **ai, status="draft")
        with self.assertRaises(ProtectedError):
            self.actor.delete()

    def test_tenure_intervals_and_quiet_hours_constraints(self):
        values = dict(room=self.room, user=self.actor, role="learner", source_kind="owner")
        self.rejects(ChatMembership, **values, quiet_timezone="UTC")
        member = ChatMembership.objects.create(**values)
        self.rejects(ChatMembership, **values)
        args = dict(membership=member, room_snapshot=self.room.pk, user_snapshot=self.actor.pk,
                    source_kind="owner", join_reason="test")
        self.rejects(ChatMembershipTenure, **args, boundary_state="final")
        self.rejects(ChatMembershipTenure, **args, visible_until_sequence=1)
        first = ChatMembershipTenure.objects.create(**args)
        self.rejects(ChatMembershipTenure, **args)
        first.left_at = timezone.now()
        first.save(update_fields=["left_at"])
        successor = ChatMembershipTenure.objects.create(**args)
        self.assertNotEqual(first.pk, successor.pk)
        self.assertEqual(member.tenures.count(), 2)

    def test_runtime_leases_are_per_replica(self):
        args = dict(role="web", release_sha="test", manifest_hash="test", supported_schema_epoch=1,
                    supported_event_epoch=1, supported_membership_epoch=1, supported_writer_epoch=1,
                    lease_expires_at=timezone.now())
        a = MessengerRuntimeInstanceLease.objects.create(instance_id=uuid.uuid4(), **args)
        self.rejects(MessengerRuntimeInstanceLease, instance_id=a.instance_id, **args)
        MessengerRuntimeInstanceLease.objects.create(instance_id=uuid.uuid4(), **args)
        self.assertEqual(MessengerRuntimeInstanceLease.objects.filter(lease_expires_at__lte=timezone.now()).count(), 2)


@skipUnless(connection.vendor == "postgresql", "PostgreSQL parallel constraint proof")
class ConcurrentSchemaTests(TransactionTestCase):
    def test_group_and_draft_claims(self):
        actor = get_user_model().objects.create_user("parallel", email="parallel@example.test")
        course = Course.objects.create(title="Schema", level="beginner")
        cohort = Cohort.objects.create(course=course, name="Test", start_date=timezone.localdate())
        for values in (
            dict(kind="academic_group", room_type="group", course_id=course.pk, cohort_id=cohort.pk),
            dict(kind="ai_private", room_type="ai", status="draft", learner_id=actor.pk),
        ):
            gate = Barrier(2)

            def claim():
                try:
                    gate.wait(timeout=10)
                    ChatRoom.objects.create(**values)
                    return True
                except IntegrityError:
                    return False
                finally:
                    connections.close_all()

            with ThreadPoolExecutor(max_workers=2) as pool:
                jobs = [pool.submit(claim) for _ in range(2)]
                self.assertEqual(sorted(job.result(timeout=15) for job in jobs), [False, True])


class MembershipMigrationTests(TransactionTestCase):
    def test_legacy_room_ids_and_messages_survive_expand(self):
        from django.db.migrations.executor import MigrationExecutor
        previous = ("messenger", "0015_alter_message_attachment")
        current = ("messenger", "0016_membership_expand")
        executor = MigrationExecutor(connection)
        restore = executor.loader.graph.leaf_nodes()
        self.addCleanup(lambda: MigrationExecutor(connection).migrate(restore))
        executor.migrate([previous])
        old = executor.loader.project_state([previous]).apps
        room = old.get_model("messenger", "ChatRoom")
        records = room.objects.bulk_create([room(room_type="ai"), room(room_type="private")])
        msg = old.get_model("messenger", "Message").objects.create(room=records[0], text="Before")
        executor = MigrationExecutor(connection)
        executor.migrate([current])
        new = executor.loader.project_state([current]).apps
        room = new.get_model("messenger", "ChatRoom")
        self.assertEqual(room.objects.filter(pk__in=[item.pk for item in records],
                                             public_id=None, kind=None, next_sequence=1).count(), 2)
        self.assertEqual(new.get_model("messenger", "Message").objects.get(pk=msg.pk).room_id, records[0].pk)
        self.assertNotEqual(room.objects.create(room_type="ai").public_id,
                            room.objects.create(room_type="ai").public_id)
        with self.assertRaisesRegex(RuntimeError, "Keep Messenger"):
            MigrationExecutor(connection).migrate([previous])
