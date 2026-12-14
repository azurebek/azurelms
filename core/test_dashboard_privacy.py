import re
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db import connection, connections
from django.test import Client, TestCase, TransactionTestCase, skipUnlessDBFeature
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from aicontrol.models import AISettings, AIUserAllowance
from bot.models import BotRuntimeSettings
from core.flags import set_flag
from core.models import OperationalSettings
from frontend.models import AuthPageSettings, LandingPage, SiteSettings
from library.models import LibrarySettings
from users.models import Notification, ReminderSettings


READ_WRITES = re.compile(r"^\s*(INSERT|UPDATE|DELETE|REPLACE)\b", re.I)


class DashboardPrivacyTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.student = users.create_user("privacy-learner", email="privacy-learner@example.test")
        cls.teacher = users.create_user("privacy-teacher", email="privacy-teacher@example.test", is_staff=True)
        cls.owner = users.create_superuser("privacy-owner", email="privacy-owner@example.test")
        cls.notification = Notification.objects.create(
            recipient=cls.student, title="Sinov bildirishnomasi", url=reverse("dashboard"),
        )

    def assert_private(self, response, status):
        self.assertEqual(response.status_code, status)
        self.assertIn("private", response["Cache-Control"])
        self.assertIn("no-store", response["Cache-Control"])
        self.assertIn("cookie", response["Vary"].lower())
        self.assertNotIn("ETag", response)

    def test_success_head_redirect_and_denied_responses_are_private(self):
        self.assert_private(self.client.get(reverse("dashboard")), 302)
        self.client.force_login(self.student)
        self.assert_private(self.client.get(reverse("dashboard"), HTTP_IF_NONE_MATCH='"old"'), 200)
        self.assert_private(self.client.head(reverse("dashboard")), 200)
        self.assert_private(self.client.get(reverse("notification_open", args=[99999])), 404)
        self.assert_private(self.client.get(reverse("notification_open", args=[self.notification.pk])), 302)
        self.assert_private(self.client.get(reverse("bot:miniapp_home")), 200)
        self.client.force_login(self.teacher)
        self.assert_private(self.client.get(reverse("teacher_dashboard")), 200)
        self.assert_private(self.client.get(reverse("backoffice_dashboard")), 403)
        self.client.force_login(self.owner)
        self.assert_private(self.client.get(reverse("backoffice_dashboard")), 200)
        set_flag("backoffice_course_workspace", enabled=True, reason="Workspace privacy regression")
        self.assert_private(self.client.get(reverse("backoffice_workspace_home")), 200)
        self.assert_private(self.client.head(reverse("backoffice_workspace_home")), 405)

    def test_dashboard_error_has_no_store(self):
        client = Client(raise_request_exception=False)
        client.force_login(self.student)
        with patch("users.views.build_student_enrollments", side_effect=RuntimeError("test render failure")):
            self.assert_private(client.get(reverse("dashboard")), 500)

    def test_learner_teacher_and_owner_render_without_business_writes(self):
        for model in (AISettings, AIUserAllowance, SiteSettings, AuthPageSettings, LandingPage,
                      BotRuntimeSettings, OperationalSettings, ReminderSettings, LibrarySettings):
            model.objects.all().delete()
        for enabled in (False, True):
            for name in ("frontend_v1_learning", "frontend_v1_teacher", "platform_calm_v1",
                         "backoffice_course_workspace"):
                set_flag(name, enabled=enabled, reason="Read-only dashboard regression")
            for user, routes in (
                (self.student, ("dashboard", "settings_billing", "bot:miniapp_home", "bot:miniapp_courses",
                                "bot:miniapp_ai", "bot:miniapp_profile")),
                (self.teacher, ("teacher_dashboard",)),
                (self.owner, ("backoffice_dashboard", "backoffice_workspace_home", "backoffice_runtime_settings")),
            ):
                self.client.force_login(user)
                for route in routes:
                    with self.subTest(route=route, v1=enabled):
                        with CaptureQueriesContext(connection) as queries:
                            if route == "backoffice_workspace_home":
                                self.assert_private(self.client.get(reverse(route)), 200 if enabled else 404)
                                self.assert_private(self.client.head(reverse(route)), 405)
                            else:
                                self.assertIn(self.client.get(reverse(route)).status_code, (200, 302))
                                self.assertIn(self.client.head(reverse(route)).status_code, (200, 302))
                                self.assertIn(self.client.get(reverse(route)).status_code, (200, 302))
                        self.assertEqual([q["sql"] for q in queries if READ_WRITES.match(q["sql"])], [])

    def test_notification_navigation_reads_only_and_post_marks_read(self):
        self.client.force_login(self.student)
        url = reverse("notification_open", args=[self.notification.pk])
        for response in (self.client.get(url), self.client.head(url)):
            self.assert_private(response, 302)
            self.notification.refresh_from_db()
            self.assertFalse(self.notification.is_read)
        response = self.client.post(url, {"open_target": "1"})
        self.assertRedirects(response, reverse("dashboard"), fetch_redirect_response=False)
        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)


@skipUnlessDBFeature("has_select_for_update")
class ParallelDashboardReadTests(TransactionTestCase):
    def test_two_tabs_read_the_same_cold_dashboard_without_provisioning(self):
        AISettings.objects.all().delete()
        user = get_user_model().objects.create_user("parallel-dashboard", email="dashboard@example.test")
        clients = [Client(), Client()]
        for client in clients:
            client.force_login(user)
        ready = Barrier(2)

        def render_dashboard(client):
            try:
                ready.wait(timeout=10)
                with CaptureQueriesContext(connection) as queries:
                    response = client.get(reverse("dashboard"))
                return response.status_code, [query["sql"] for query in queries if READ_WRITES.match(query["sql"])]
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = [pool.submit(render_dashboard, client) for client in clients]
            self.assertEqual([result.result(timeout=30) for result in results], [(200, []), (200, [])])
        self.assertFalse(AISettings.objects.exists())
        self.assertFalse(AIUserAllowance.objects.filter(user=user).exists())
