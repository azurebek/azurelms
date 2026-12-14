from urllib.parse import parse_qs, urlparse
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from aicontrol.models import FeatureFlag
from bot.test_miniapp_parity import TEST_TOKEN, make_init_data, post_miniapp_login
from frontend.a11y_probe import missing_fragment_targets, probe


User = get_user_model()


class CalmMiniAppTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="calm-mini",
            email="calm-mini@example.test",
            password="x",
            telegram_id=770001,
            total_xp=85,
        )
        self.client.force_login(self.user)

    def set_calm(self, enabled):
        FeatureFlag.objects.update_or_create(
            slug="platform_calm_v1", defaults={"enabled": enabled}
        )

    def test_flag_off_keeps_the_existing_templates_and_bytes(self):
        FeatureFlag.objects.filter(slug="platform_calm_v1").delete()
        default_home = self.client.get(reverse("bot:miniapp_home"))
        self.set_calm(False)
        explicit_home = self.client.get(reverse("bot:miniapp_home"))

        self.assertEqual(default_home.content, explicit_home.content)
        self.assertTemplateUsed(explicit_home, "bot/miniapp_home.html")
        self.assertContains(explicit_home, "/static/css/miniapp.css?v=20260721-1")
        for name, template in (
            ("bot:miniapp_courses", "bot/miniapp_courses.html"),
            ("bot:miniapp_ai", "bot/miniapp_ai.html"),
            ("bot:miniapp_profile", "bot/miniapp_profile.html"),
        ):
            with self.subTest(name=name):
                self.assertTemplateUsed(self.client.get(reverse(name)), template)

    def test_flag_on_uses_native_tabs_and_external_handoffs(self):
        self.set_calm(True)
        home = self.client.get(reverse("bot:miniapp_home"))

        self.assertTemplateUsed(home, "frontend_v1/calm/bot/miniapp_home.html")
        self.assertContains(home, "frontend_v1/css/calm-miniapp.css")
        self.assertNotContains(home, "/static/css/miniapp.css")
        self.assertNotContains(home, '<iframe')
        self.assertContains(home, f'href="{reverse("bot:miniapp_courses")}"')
        self.assertContains(home, f'href="{reverse("bot:miniapp_ai")}"')
        self.assertContains(home, ">Menyu</span>")
        self.assertContains(home, "85")
        html = home.content.decode()
        self.assertEqual([(item.rule, item.detail) for item in probe(html)], [])
        self.assertEqual(missing_fragment_targets(html), [])

        for name, text in (
            ("bot:miniapp_courses", "Darslarim"),
            ("bot:miniapp_ai", "Suhbatni brauzerda ochish"),
            ("bot:miniapp_profile", "To‘lovlar"),
        ):
            with self.subTest(name=name):
                response = self.client.get(reverse(name))
                self.assertTemplateUsed(
                    response, "frontend_v1/calm/bot/miniapp_home.html"
                )
                self.assertNotContains(response, "<iframe")
                self.assertContains(response, text)

    def test_calm_home_presents_only_an_allowlisted_web_handoff(self):
        self.set_calm(True)
        internal = self.client.get(
            reverse("bot:miniapp_home"), {"target": reverse("exam_center")}
        )
        self.assertEqual(internal.context["miniapp_handoff_url"], reverse("exam_center"))

        recursive = self.client.get(
            reverse("bot:miniapp_home"), {"target": reverse("bot:miniapp_ai")}
        )
        self.assertEqual(recursive.context["miniapp_handoff_url"], "")

        external = self.client.get(
            reverse("bot:miniapp_home"), {"target": "https://example.com/"}
        )
        self.assertNotContains(external, "example.com")
        self.assertEqual(external.context["miniapp_handoff_url"], "")

    def test_local_calm_preview_uses_an_ordinary_web_session(self):
        self.set_calm(True)
        with patch("bot.views.settings.IS_LOCAL", True):
            response = self.client.get(reverse("bot:miniapp_entry"), {"preview": "1"})

        self.assertRedirects(
            response, reverse("bot:miniapp_home"), fetch_redirect_response=False
        )
        self.assertNotIn("telegram_miniapp", self.client.session)

    @override_settings(TELEGRAM_BOT_TOKEN=TEST_TOKEN)
    def test_calm_auth_lands_on_the_handoff_confirmation(self):
        self.set_calm(True)
        self.client.logout()
        response = post_miniapp_login(
            self.client, make_init_data(self.user.telegram_id), destination=reverse("exam_center"),
        )

        self.assertEqual(response.status_code, 200)
        redirect = response.json()["redirect"]
        parsed = urlparse(redirect)
        self.assertEqual(parsed.path, reverse("bot:miniapp_home"))
        self.assertEqual(parse_qs(parsed.query)["target"], [reverse("exam_center")])
        self.assertTrue(self.client.session["telegram_miniapp"])

    def test_calm_and_legacy_home_keep_the_same_query_budget(self):
        self.set_calm(False)
        with CaptureQueriesContext(connection) as legacy_queries:
            self.client.get(reverse("bot:miniapp_home"))
        self.set_calm(True)
        with CaptureQueriesContext(connection) as calm_queries:
            self.client.get(reverse("bot:miniapp_home"))

        self.assertLessEqual(len(calm_queries), len(legacy_queries))

    @override_settings(TELEGRAM_BOT_TOKEN=TEST_TOKEN)
    def test_canonical_calm_page_stays_unframed_with_a_miniapp_session(self):
        for slug in ("platform_calm_v1", "frontend_v1_learning"):
            FeatureFlag.objects.update_or_create(slug=slug, defaults={"enabled": True})
        self.client.logout()
        self.assertEqual(post_miniapp_login(self.client, make_init_data(self.user.telegram_id)).status_code, 200)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response["X-Frame-Options"], "DENY")
        self.assertNotContains(response, "frontend_v1/js/mini-frame.js")
