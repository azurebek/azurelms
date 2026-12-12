import json
import tempfile
from datetime import timedelta
from io import StringIO
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from cohorts.models import Cohort, Enrollment
from courses.models import Course
from .integrity import audit_messenger
from .models import AIResponseRun, ChatRoom, ChatRoomUserState, Message, SmartFormSession


class AuditTests(TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.enterContext(self.settings(PRIVATE_MEDIA_ROOT=self.root))
        self.user = get_user_model().objects.create_user("hidden-learner", email="hidden@example.test")

    def room(self, kind="ai"):
        room = ChatRoom.objects.create(room_type=kind, name="private title")
        room.participants.add(self.user)
        return room

    def report(self):
        output = StringIO()
        with CaptureQueriesContext(connection) as captured:
            call_command("audit_messenger", "--dry-run", "--json-output", stdout=output)
        for query in captured:
            self.assertNotIn(query["sql"].split()[0], ["INSERT", "DELETE", "UPDATE"])
        for secret in ("private title", "hidden", "private text", "private-name"):
            self.assertNotIn(secret, output.getvalue())
        return json.loads(output.getvalue())

    def test_two_topics_valid_large_rehearsal_deterministic_and_bounded(self):
        a, b = self.room(), self.room()
        Message.objects.bulk_create([
            Message(room=a if i % 2 else b, sender=self.user, text="private text")
            for i in range(10000)
        ], batch_size=500)
        Message.objects.update(created_at=timezone.now())
        with CaptureQueriesContext(connection) as queries:
            result = audit_messenger()
        self.assertLess(len(queries), 18)
        self.assertEqual(result["findings"], {})
        self.assertEqual(result["messages"], 10000)
        self.assertEqual(result, self.report())

    def test_conservative_ambiguity_and_stable_form_sources(self):
        self.room()
        self.room()
        for _ in range(2):
            SmartFormSession.objects.create(chat_room=self.room(), schema_name="hidden-schema")
        self.room("private")
        self.room("unknown")
        self.room("group")
        empty = ChatRoom.objects.create(room_type="ai")
        ChatRoomUserState.objects.create(user=self.user, room=empty, last_read_at=timezone.now()+timedelta(days=1))
        findings = self.report()["findings"]
        self.assertEqual(findings["duplicate_empty_draft"]["count"], 1)
        self.assertEqual(findings["duplicate_form"]["count"], 1)
        self.assertTrue({"direct_subject_ambiguous", "group_missing_cohort", "ai_owner_ambiguous",
                         "invalid_kind", "state_without_member", "invalid_read_time"} <= findings.keys())

    def test_wrong_assignment_and_duplicate_groups_do_not_auto_repair(self):
        teacher = get_user_model().objects.create_user("tutor", email="teacher@example.test", is_staff=True)
        course = Course.objects.create(instructor=teacher, title="Test", level="beginner")
        cohort = Cohort.objects.create(course=course, name="A", start_date=timezone.localdate())
        Enrollment.objects.create(cohort=cohort, student=self.user, status="active")
        duplicate = ChatRoom.objects.create(room_type="group", cohort=cohort)
        stranger = get_user_model().objects.create_user("other", email="other@example.test", is_staff=True)
        duplicate.participants.add(stranger)
        direct = self.room("private")
        owner = get_user_model().objects.create_superuser("owner", "owner@example.test", password=None)
        direct.participants.add(owner)
        Message.objects.create(room=direct, text="private text", is_ai_response=True)
        findings = self.report()["findings"]
        self.assertIn("direct_superuser_review", findings)
        self.assertIn("shared_ai_history_review", findings)
        self.assertTrue({"duplicate_group", "group_missing_member", "group_extra_member",
                         "direct_tutor_mismatch", "duplicate_direct"} <= findings.keys())

    def test_attachment_and_run_report_omits_all_names_and_content(self):
        a, b = self.room(), self.room()
        folder = self.root / "messenger/attachments"
        folder.mkdir(parents=True)
        (folder / "private-name.txt").write_text("private text", encoding="utf8")
        rows = Message.objects.bulk_create([
            Message(room=a, sender=self.user, attachment="messenger/attachments/hidden.txt"),
            Message(room=a, sender=self.user, attachment_name="hidden"),
            Message(room=a, sender=self.user, attachment="outside.txt"),
        ])
        run = AIResponseRun.objects.create(room=b, student=self.user, user_message=rows[0])
        AIResponseRun.objects.filter(pk=run.pk).update(updated_at=timezone.now()-timedelta(days=1))
        result = self.report()
        self.assertTrue({"run_stalled", "run_message_mismatch", "attachment_missing", "attachment_orphan",
                         "attachment_kind_mismatch", "attachment_outside_scope"} <= result["findings"].keys())
        self.assertEqual(result, self.report())
