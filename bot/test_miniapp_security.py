from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from collections import deque
from threading import Barrier
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.db import DatabaseError, connections
from django.test import Client, SimpleTestCase, TestCase, TransactionTestCase, override_settings, skipUnlessDBFeature
from django.urls import reverse
from django.utils import timezone

from core.flags import set_flag

from .miniapp import MAX_BODY_BYTES
from .miniapp_http import MiniAppBodyLimit
from .miniapp_security import purge_expired_launches
from .models import MiniAppLaunch
from .test_miniapp_parity import TEST_TOKEN, make_init_data, post_miniapp_login, prepare_miniapp_post


def learner(name="miniapp-learner", telegram_id=87111, **flags):
    return get_user_model().objects.create_user(
        name, email=f"{name}@example.test", telegram_id=telegram_id, password="test-password", **flags,
    )


class MiniAppBodyLimitTests(SimpleTestCase):
    async def test_asgi_accepts_the_limit_and_rejects_larger_requests_before_the_view(self):
        for extra, status in ((0, 204), (1, 413)):
            sent = []
            received = []
            events = deque([
                {"type": "http.request", "body": b" " * MAX_BODY_BYTES, "more_body": True},
                {"type": "http.request", "body": b" " * extra, "more_body": False},
            ])

            async def receive():
                return events.popleft()

            async def send(event):
                sent.append(event)

            async def inner(scope, wrapped_receive, wrapped_send):
                received.append(await wrapped_receive())
                await wrapped_send({"type": "http.response.start", "status": 204, "headers": []})

            await MiniAppBodyLimit(inner)({"path": reverse("bot:miniapp_auth"), "method": "POST"}, receive, send)
            self.assertEqual(sent[0]["status"], status)
            self.assertEqual(len(received), 1 if status == 204 else 0)
            if received:
                self.assertEqual(len(received[0]["body"]), MAX_BODY_BYTES)


@override_settings(TELEGRAM_BOT_TOKEN=TEST_TOKEN)
class MiniAppSecurityTests(TestCase):
    def setUp(self):
        self.user = learner()
        self.client = Client(enforce_csrf_checks=True)
        self.auth_url = reverse("bot:miniapp_auth")

    def sign_in(self, *, query_id="fresh", client=None):
        return post_miniapp_login(client or self.client, make_init_data(self.user.telegram_id, query_id=query_id))

    def test_success_rotates_session_and_repeated_assertion_keeps_one_launch(self):
        init_data = make_init_data(self.user.telegram_id)
        request = prepare_miniapp_post(self.client, init_data)
        former_key = self.client.session.session_key
        response = self.client.post(self.auth_url, **request)
        self.assertEqual(response.status_code, 200)
        self.assertNotEqual(self.client.session.session_key, former_key)
        self.assertEqual(self.client.session["telegram_miniapp"]["actor"], self.user.pk)

        other = Client(enforce_csrf_checks=True)
        denied = post_miniapp_login(other, init_data)
        self.assertEqual(denied.status_code, 403)
        self.assertNotIn("_auth_user_id", other.session)
        self.assertEqual(MiniAppLaunch.objects.count(), 1)

    def test_csrf_and_browser_binding_are_required(self):
        request = prepare_miniapp_post(self.client, make_init_data(self.user.telegram_id))
        no_csrf = {key: value for key, value in request.items() if key != "HTTP_X_CSRFTOKEN"}
        self.assertEqual(self.client.post(self.auth_url, **no_csrf).status_code, 403)
        other = Client(enforce_csrf_checks=True)
        other_headers = prepare_miniapp_post(other, make_init_data(self.user.telegram_id))
        response = other.post(self.auth_url, **{**request, "HTTP_X_CSRFTOKEN": other_headers["HTTP_X_CSRFTOKEN"]})
        self.assertEqual(response.status_code, 403)
        self.assertFalse(MiniAppLaunch.objects.exists())

    def test_bad_age_missing_policy_storage_and_wrong_request_types_fail_closed(self):
        now = timezone.now().timestamp()
        for date in (now - 600, now + 60):
            data = make_init_data(self.user.telegram_id, auth_date=date)
            self.assertEqual(post_miniapp_login(self.client, data).status_code, 403)
        request = prepare_miniapp_post(self.client, make_init_data(self.user.telegram_id))
        for body, kind, status in (("{}", "text/plain", 415), ("{}" * 9000, "application/json", 413)):
            response = self.client.post(self.auth_url, **{**request, "data": body, "content_type": kind})
            self.assertEqual(response.status_code, status)
        with patch("bot.miniapp_security.MiniAppLaunch.objects.create", side_effect=DatabaseError("test store")):
            self.assertEqual(self.client.post(self.auth_url, **request).status_code, 503)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_link_and_privilege_changes_invalidate_the_session_before_normal_web(self):
        for field, replacement in (("is_staff", True), ("is_superuser", True), ("is_active", False), ("telegram_id", None)):
            with self.subTest(field=field):
                self.client.logout()
                self.assertEqual(self.sign_in(query_id=field).status_code, 200)
                get_user_model().objects.filter(pk=self.user.pk).update(**{field: replacement})
                response = self.client.get(reverse("dashboard"))
                self.assertEqual(response.status_code, 403)
                self.assertNotIn("telegram_miniapp", self.client.session)
                get_user_model().objects.filter(pk=self.user.pk).update(**{field: getattr(self.user, field)})

    def test_bootstrap_denies_privileged_accounts_and_existing_identity_swaps(self):
        staff = learner("miniapp-staff", 88112, is_staff=True)
        owner = learner("miniapp-owner", 88113, is_staff=True, is_superuser=True)
        for user in (staff, owner):
            self.assertEqual(post_miniapp_login(self.client, make_init_data(user.telegram_id)).status_code, 403)
        self.client.force_login(self.user)
        other = learner("other-miniapp-learner", 88114)
        self.assertEqual(post_miniapp_login(self.client, make_init_data(other.telegram_id)).status_code, 403)
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)
        self.assertFalse(MiniAppLaunch.objects.exists())

    def test_global_capability_grant_ends_the_miniapp_session(self):
        self.assertEqual(self.sign_in().status_code, 200)
        self.user.user_permissions.add(Permission.objects.get(content_type__app_label="core", codename="ops_global_view"))
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 403)
        self.assertNotIn("telegram_miniapp", self.client.session)

    def test_only_native_page_activity_renews_idle_and_absolute_boundary_is_fixed(self):
        self.assertEqual(self.sign_in().status_code, 200)
        before = self.client.session["telegram_miniapp"]
        one_minute = timezone.now() + timedelta(minutes=1)
        with patch("bot.miniapp_security.timezone.now", return_value=one_minute):
            browser = self.client.get(reverse("dashboard"))
            self.assertEqual(browser["X-Frame-Options"], "DENY")
            self.assertEqual(self.client.session["telegram_miniapp"], before)
            native = self.client.get(reverse("bot:miniapp_courses"))
            self.assertNotIn("X-Frame-Options", native)
            self.assertIn("https://web.telegram.org", native["Content-Security-Policy"])
            after = self.client.session["telegram_miniapp"]
        self.assertGreater(after["last_seen"], before["last_seen"])
        self.assertEqual(after["absolute_deadline"], before["absolute_deadline"])
        with patch("bot.miniapp_security.timezone.now", return_value=one_minute + timedelta(minutes=16)):
            self.assertNotEqual(self.client.get(reverse("dashboard")).status_code, 200)

    def test_launch_kill_switch_denies_and_store_purge_keeps_unexpired_rows(self):
        self.assertEqual(self.sign_in().status_code, 200)
        launch = MiniAppLaunch.objects.get()
        self.assertEqual(purge_expired_launches(now=launch.expires_at - timedelta(seconds=1)), 0)
        self.assertEqual(purge_expired_launches(now=launch.expires_at), 1)
        set_flag("telegram_miniapp_launch", enabled=False, reason="Mini App kill switch regression")
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 403)
        self.assertEqual(self.client.get(reverse("bot:miniapp_entry")).status_code, 503)

    @override_settings(MINIAPP_ACCOUNT_RATE_PER_MINUTE=1)
    def test_account_rate_limit_survives_switching_browsers(self):
        self.assertEqual(self.sign_in().status_code, 200)
        other = Client(enforce_csrf_checks=True)
        denied = self.sign_in(query_id="other-assertion", client=other)
        self.assertEqual(denied.status_code, 429)
        self.assertEqual(denied["Retry-After"], "60")
        self.assertEqual(MiniAppLaunch.objects.count(), 1)

    def test_consumption_remains_committed_if_session_creation_fails(self):
        data = make_init_data(self.user.telegram_id)
        first = Client(enforce_csrf_checks=True, raise_request_exception=False)
        with patch("bot.views.login", side_effect=RuntimeError("test session fault")):
            self.assertEqual(post_miniapp_login(first, data).status_code, 500)
        self.assertEqual(MiniAppLaunch.objects.count(), 1)
        second = Client(enforce_csrf_checks=True)
        self.assertEqual(post_miniapp_login(second, data).status_code, 403)
        self.assertEqual(self.sign_in(query_id="relaunch", client=first).status_code, 200)


@skipUnlessDBFeature("has_select_for_update")
@override_settings(TELEGRAM_BOT_TOKEN=TEST_TOKEN)
class AtomicMiniAppLaunchTests(TransactionTestCase):
    def test_parallel_browser_launches_create_only_one_session(self):
        user = learner()
        assertion = make_init_data(user.telegram_id)
        clients = [Client(enforce_csrf_checks=True) for _ in range(2)]
        requests = [prepare_miniapp_post(client, assertion) for client in clients]
        start = Barrier(2)

        def send(client, data):
            try:
                start.wait(timeout=10)
                return client.post(reverse("bot:miniapp_auth"), **data).status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = [pool.submit(send, client, data) for client, data in zip(clients, requests)]
            self.assertEqual(sorted(item.result(timeout=30) for item in results), [200, 403])
        self.assertEqual(MiniAppLaunch.objects.count(), 1)
