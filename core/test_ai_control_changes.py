import re
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.db import close_old_connections, connections
from django.test import Client, RequestFactory, TestCase, TransactionTestCase, skipUnlessDBFeature
from django.urls import reverse
from django.utils import timezone

from aicontrol.control_service import ChangeConflict, confirm_change, make_revision, prepare_change
from aicontrol.models import (
    MAX_TOKEN_COUNT, AIPlanPolicy, AISettings, AISupplyState, AIUsageResetEvent, AIUserAllowance, SystemAuditEvent,
)
from bot.models import TelegramOutbox
from cohorts.models import Cohort, Enrollment
from courses.models import Course
from subscriptions.models import Plan
from users.models import Notification


def event_notification_count():
    return Notification.objects.filter(external_key__startswith="ai-limit-event-").count()


class AIControlChangeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.owner = user.objects.create_superuser("ai-owner", "owner@example.test")
        cls.other_owner = user.objects.create_superuser("ai-owner-other", "other-owner@example.test")
        cls.staff = user.objects.create_user("ai-staff", "staff@example.test", is_staff=True)
        cls.student = user.objects.create_user("ai-student", "student@example.test", telegram_id=19111)
        cls.other = user.objects.create_user("ai-outsider", "outsider@example.test", telegram_id=19112)
        course = Course.objects.create(title="AI control test")
        cls.cohort = Cohort.objects.create(name="Sinov guruhi", course=course, start_date=timezone.localdate())
        cls.plan = Plan.objects.create(name="Sinov tarifi", price=100000)
        cls.other_plan = Plan.objects.create(name="Boshqa tarif", price=200000)

    def setUp(self):
        self.url = reverse("backoffice_ai_control")
        self.client.force_login(self.owner)

    def get_form(self, command, plan=None):
        page = self.client.get(self.url)
        if plan:
            return next(row["form"] for row in page.context["plan_rows"] if row["plan"] == plan)
        return page.context[command]

    def settings_data(self, form=None, **overrides):
        form = self.get_form("save_settings") if form is None else form
        return {
            "action": "save_settings", "revision": form.initial["revision"],
            "change_reason": "Sinov uchun foydalanuvchi limitlari",
            "enforcement_enabled": "on", "exempt_staff": "on",
            "default_5h_token_limit": "77000", "default_weekly_token_limit": "888000", **overrides,
        }

    def event_data(self, **overrides):
        return {
            "action": "apply_event", "revision": self.get_form("apply_event").initial["revision"],
            "scope": "all", "kind": "bonus", "window": "5h",
            "bonus_tokens": "200", "change_reason": "Guruh mashqi uchun", **overrides,
        }

    def preview(self, data):
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200, response.context.get("error") if response.context else None)
        preview = response.context["preview"]
        self.assertContains(response, "Tasdiqlash va qo‘llash")
        return preview.approval, response

    def confirm(self, approval, **overrides):
        return self.client.post(self.url, {
            "action": "confirm_change", "approval": approval, "confirmed": "on", **overrides,
        })

    def test_cold_read_on_ai_and_control_center_creates_no_ai_rows(self):
        for route in ("backoffice_ai_control", "backoffice_control"):
            self.assertEqual(self.client.get(reverse(route)).status_code, 200)
        self.assertFalse(AISettings.objects.exists())
        self.assertFalse(AISupplyState.objects.exists())
        self.assertFalse(AIUserAllowance.objects.exists())
        self.assertFalse(SystemAuditEvent.objects.exists())

    def test_rendered_edit_and_confirm_forms_submit_with_csrf_enforced(self):
        self.client = Client(enforce_csrf_checks=True)
        self.client.force_login(self.owner)
        page = self.client.get(self.url)
        token_pattern = r'<form method="post" class="aic-form">\s*<input type="hidden" name="csrfmiddlewaretoken" value="([A-Za-z0-9]+)"'
        tokens = re.findall(token_pattern, page.content.decode())
        self.assertEqual(len(tokens), 3 + len(page.context["plan_rows"]))
        data = self.settings_data(page.context["save_settings"])
        self.assertEqual(self.client.post(self.url, data).status_code, 403)
        approval, preview = self.preview({**data, "csrfmiddlewaretoken": tokens[0]})
        token, = re.findall(token_pattern, preview.content.decode())
        self.assertEqual(self.confirm(approval).status_code, 403)
        self.assertEqual(self.confirm(approval, csrfmiddlewaretoken=token).status_code, 302)

    def test_global_settings_are_audited_and_preserve_model_effort(self):
        current = AISettings.objects.create(default_model="usual-model", default_effort="high")
        data = self.settings_data(default_model="", default_effort="")
        approval, response = self.preview(data)
        self.assertContains(response, "77000")
        current.refresh_from_db()
        self.assertEqual(current.default_5h_token_limit, 100000)
        self.assertFalse(SystemAuditEvent.objects.exists())
        self.assertEqual(self.confirm(approval, confirmed="").status_code, 400)
        self.assertEqual(self.confirm(approval + "altered").status_code, 409)
        self.assertEqual(self.confirm(approval, default_model="tampered").status_code, 302)
        self.assertEqual(self.confirm(approval).status_code, 409)
        current.refresh_from_db()
        self.assertEqual((current.default_model, current.default_effort), ("usual-model", "high"))
        self.assertEqual((current.default_5h_token_limit, current.default_weekly_token_limit), (77000, 888000))
        self.assertEqual(current.updated_by, self.owner)
        audit = SystemAuditEvent.objects.get(action="ai.limits.update")
        self.assertEqual(audit.actor, self.owner)
        self.assertEqual(audit.reason, data["change_reason"])
        self.assertEqual(audit.before["default_5h_token_limit"], 100000)
        self.assertEqual(audit.after["default_5h_token_limit"], 77000)
        self.assertTrue(audit.idempotency_key)

    def test_zero_limits_are_explicit_and_wrong_or_empty_values_do_not_write(self):
        original = self.settings_data()
        for value in ("", "text", "-1", str(MAX_TOKEN_COUNT + 1), "999999"):
            with self.subTest(value=value):
                response = self.client.post(self.url, {**original, "default_5h_token_limit": value})
                self.assertContains(response, "O‘zgarishni tekshirish", status_code=400)
                self.assertTrue(response.context["save_settings"].errors["default_5h_token_limit"]
                                if value != "999999" else response.context["save_settings"].errors["default_weekly_token_limit"])
        self.assertEqual(self.client.post(self.url, {**original, "change_reason": "   "}).status_code, 400)
        no_op = {**original, "default_5h_token_limit": "100000", "default_weekly_token_limit": "1000000"}
        self.assertContains(self.client.post(self.url, no_op), "Qiymatlar o‘zgarmadi")
        self.assertFalse(AISettings.objects.exists())
        self.assertFalse(SystemAuditEvent.objects.exists())
        approval, _ = self.preview({**original, "default_5h_token_limit": "0", "default_weekly_token_limit": "0"})
        self.assertEqual(self.confirm(approval).status_code, 302)
        self.assertEqual(AISettings.current().default_5h_token_limit, 0)

    def test_advanced_keeps_missing_model_and_allows_an_explicit_blank(self):
        initial = AISettings.objects.create(default_model="stored-model", default_effort="medium")
        form = self.get_form("save_advanced")
        data = {name: value for name, value in form.initial.items() if not isinstance(value, bool) or value}
        del data["default_model"]
        data.update(action="save_advanced", change_reason="Budjetni sozlash", supply_daily_request_limit=50, default_effort="")
        approval, _ = self.preview(data)
        self.assertEqual(self.confirm(approval).status_code, 302)
        initial.refresh_from_db()
        self.assertEqual((initial.default_model, initial.default_effort), ("stored-model", ""))
        self.assertEqual(initial.supply_daily_request_limit, 50)
        audit = SystemAuditEvent.objects.get(action="ai.settings.update")
        self.assertEqual(audit.before["default_effort"], "medium")
        self.assertEqual(audit.after["default_effort"], "")

    def test_stale_and_other_owner_cannot_apply_a_preview(self):
        first, _ = self.preview(self.settings_data())
        second, _ = self.preview(self.settings_data(default_5h_token_limit="77800"))
        self.client.force_login(self.other_owner)
        self.assertEqual(self.confirm(second).status_code, 409)
        self.client.force_login(self.staff)
        self.assertEqual(self.confirm(second).status_code, 302)
        self.client.force_login(self.owner)
        self.assertEqual(self.confirm(first).status_code, 302)
        self.assertEqual(self.confirm(second).status_code, 409)
        self.assertEqual(AISettings.current().default_5h_token_limit, 77000)
        self.assertEqual(SystemAuditEvent.objects.count(), 1)

    def test_plan_policy_validates_target_and_limits_and_audits_each_change(self):
        data = {
            "action": "save_policy", "revision": self.get_form("save_policy", self.plan).initial["revision"],
            "plan_id": self.plan.pk, "token_limit_5h": "20000", "token_limit_weekly": "200000", "is_active": "on",
            "change_reason": "Tarif uchun limit",
        }
        self.assertEqual(self.client.post(self.url, {**data, "token_limit_weekly": "19"}).status_code, 400)
        self.assertEqual(self.client.post(self.url, {**data, "plan_id": "bad-target"}).status_code, 400)
        self.assertEqual(self.client.post(self.url, {**data, "plan_id": self.other_plan.pk}).status_code, 409)
        approval, _ = self.preview(data)
        self.assertFalse(AIPlanPolicy.objects.filter(plan=self.plan).exists())
        self.assertEqual(self.confirm(approval, confirmed="").status_code, 400)
        self.assertEqual(self.confirm(approval).status_code, 302)
        self.assertEqual(self.confirm(approval).status_code, 409)
        self.assertEqual(self.client.post(self.url, data).status_code, 409)
        policy = AIPlanPolicy.objects.get(plan=self.plan)
        self.assertTrue(policy.is_active)
        self.assertEqual(policy.token_limit_weekly, 200000)
        audit = SystemAuditEvent.objects.get(action="ai.plan_policy.update")
        self.assertEqual(audit.target_id, str(policy.pk))
        self.assertTrue(audit.after["is_active"])
        self.assertFalse(audit.before["is_active"])
        new_data = {**data, "revision": self.get_form("save_policy", self.plan).initial["revision"]}
        self.assertContains(self.client.post(self.url, new_data), "Qiymatlar o‘zgarmadi")
        new_data.pop("is_active")
        approval, _ = self.preview(new_data)
        self.assertEqual(self.confirm(approval).status_code, 302)
        policy.refresh_from_db()
        self.assertFalse(policy.is_active)
        self.assertEqual(SystemAuditEvent.objects.filter(action="ai.plan_policy.update").count(), 2)

    def test_scope_window_kind_and_bonus_validation(self):
        invalid = (
            {"scope": "plan"}, {"scope": "cohort", "cohort_id": 9999999},
            {"scope": "all", "plan_id": self.plan.pk},
            {"scope": "cohort", "cohort_id": self.cohort.pk, "plan_id": self.plan.pk},
            {"scope": "anything"}, {"window": "nope"}, {"kind": "nope"},
            {"bonus_tokens": "0"}, {"bonus_tokens": "-1"}, {"bonus_tokens": str(MAX_TOKEN_COUNT + 1)},
            {"kind": "reset", "bonus_tokens": "1"}, {"change_reason": ""},
            {},  # no eligible people in the default valid scope
        )
        data = self.event_data()
        for override in invalid:
            with self.subTest(override=override):
                self.assertEqual(self.client.post(self.url, {**data, **override}).status_code, 400)
        self.assertFalse(AISettings.objects.exists())
        self.assertFalse(AIUsageResetEvent.objects.exists())
        self.assertFalse(SystemAuditEvent.objects.exists())

    def test_reset_and_bonus_target_expected_users_and_are_audited_once(self):
        Enrollment.objects.create(student=self.student, cohort=self.cohort, plan=self.plan)
        AIUserAllowance.objects.create(user=self.student)
        AIUserAllowance.objects.create(user=self.other)
        bonus_data = self.event_data(scope="plan", plan_id=self.plan.pk)
        bonus, response = self.preview(bonus_data)
        # A second preview of the same original form shares the one-time key.
        second_bonus, _ = self.preview(bonus_data)
        self.assertContains(response, self.plan.name)
        self.assertContains(response, "Foydalanuvchilar soni")
        self.assertEqual(event_notification_count(), 0)
        self.assertEqual(self.confirm(bonus).status_code, 302)
        self.assertEqual(self.confirm(second_bonus).status_code, 409)
        self.assertEqual(self.confirm(bonus).status_code, 409)
        reset, _ = self.preview(self.event_data(
            scope="cohort", cohort_id=self.cohort.pk, kind="reset", window="weekly", bonus_tokens="",
        ))
        self.assertEqual(self.confirm(reset).status_code, 302)
        self.assertEqual(self.confirm(reset).status_code, 409)
        student = AIUserAllowance.objects.get(user=self.student)
        outsider = AIUserAllowance.objects.get(user=self.other)
        self.assertEqual((student.bonus_5h_tokens, student.bonus_weekly_tokens), (200, 0))
        self.assertEqual(outsider.bonus_5h_tokens, 0)
        self.assertIsNone(student.reset_5h_at)
        self.assertIsNotNone(student.reset_weekly_at)
        self.assertIsNone(outsider.reset_weekly_at)
        self.assertEqual(event_notification_count(), 2)
        self.assertEqual(AIUsageResetEvent.objects.count(), 2)
        self.assertEqual(TelegramOutbox.objects.filter(notification__external_key__startswith="ai-limit-event-").count(), 2)
        for kind in ("reset", "bonus"):
            audit = SystemAuditEvent.objects.get(action=f"ai.usage.{kind}")
            self.assertEqual(audit.actor, self.owner)
            self.assertEqual(audit.after["affected_count"], 1)

    def test_scope_membership_change_rejects_confirmation_even_if_count_equal(self):
        allowance = AIUserAllowance.objects.create(user=self.student)
        approval, _ = self.preview(self.event_data())
        allowance.delete()
        AIUserAllowance.objects.create(user=self.other)
        self.assertEqual(self.confirm(approval).status_code, 409)
        self.assertFalse(AIUsageResetEvent.objects.exists())

    def test_bonus_overflow_and_failed_audit_roll_back_everything(self):
        first = AIUserAllowance.objects.create(user=self.student)
        AIUserAllowance.objects.create(user=self.other, bonus_5h_tokens=MAX_TOKEN_COUNT)
        approval, _ = self.preview(self.event_data())
        self.assertEqual(self.confirm(approval).status_code, 400)
        first.refresh_from_db()
        self.assertEqual(first.bonus_5h_tokens, 0)
        self.assertEqual(event_notification_count(), 0)
        self.assertFalse(AIUsageResetEvent.objects.exists())
        approval, _ = self.preview(self.event_data(kind="reset", bonus_tokens=""))
        with patch("aicontrol.control_service.record_audit_event", side_effect=RuntimeError("audit unavailable")):
            with self.assertRaisesMessage(RuntimeError, "audit unavailable"):
                self.confirm(approval)
        first.refresh_from_db()
        self.assertIsNone(first.reset_5h_at)
        self.assertFalse(AISettings.objects.exists())
        self.assertFalse(AIUsageResetEvent.objects.exists())
        self.assertEqual(event_notification_count(), 0)
        self.assertFalse(SystemAuditEvent.objects.exists())

    def test_admin_limits_policies_events_and_allowances_are_read_only(self):
        request = RequestFactory().get("/admin/")
        request.user = self.owner
        for model in (AISettings, AIPlanPolicy, AIUsageResetEvent, AIUserAllowance):
            with self.subTest(model=model.__name__):
                model_admin = admin.site._registry[model]
                self.assertTrue(model_admin.has_view_permission(request))
                self.assertFalse(model_admin.has_change_permission(request))
                self.assertFalse(model_admin.has_add_permission(request))
                self.assertFalse(model_admin.has_delete_permission(request))
                self.assertEqual(model_admin.get_actions(request), {})
                request.user = self.staff
                self.assertFalse(model_admin.has_view_permission(request))
                request.user = self.owner


class AIControlConcurrencyTests(TransactionTestCase):
    @skipUnlessDBFeature("has_select_for_update")
    def test_duplicate_confirmations_cannot_double_credit_bonus(self):
        owner = get_user_model().objects.create_superuser("concurrency-owner", "co@example.test")
        learner = get_user_model().objects.create_user("concurrency-learner", "cl@example.test")
        AIUserAllowance.objects.create(user=learner)
        revision = make_revision(owner, "apply_event", settings=AISettings.current())
        preview = prepare_change(actor=owner, command="apply_event", cleaned={
            "revision": revision, "change_reason": "Bir martalik bonus",
            "scope": "all", "cohort_id": None, "plan_id": None, "kind": "bonus", "window": "both", "bonus_tokens": 100,
        })
        start = Barrier(2)

        def submit():
            close_old_connections()
            try:
                request = RequestFactory().post("/backoffice/ai-control/")
                request.user = owner
                start.wait(timeout=15)
                try:
                    confirm_change(request=request, approval=preview.approval, confirmed=True)
                except ChangeConflict:
                    return "conflict"
                return "applied"
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            submitted = [pool.submit(submit) for _ in range(2)]
            self.assertCountEqual([future.result(timeout=30) for future in submitted], ["applied", "conflict"])
        allowance = AIUserAllowance.objects.get(user=learner)
        self.assertEqual((allowance.bonus_5h_tokens, allowance.bonus_weekly_tokens), (100, 100))
        self.assertEqual(AIUsageResetEvent.objects.count(), 1)
        self.assertEqual(SystemAuditEvent.objects.filter(action="ai.usage.bonus").count(), 1)
        self.assertEqual(event_notification_count(), 1)
