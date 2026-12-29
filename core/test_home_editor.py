"""Bosh sahifa bloklari muharriri: HTTP adapteri."""
import json
import tempfile

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from aicontrol.models import FeatureFlag
from frontend import home_blocks
from frontend.models import HomePageImage, HomePageState, HomePageVersion
from frontend.test_home_blocks import edited, picture


class HomeEditorTests(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_superuser("editor-owner", email="editor-owner@example.test")
        self.client.force_login(self.owner)
        self.enterContext(self.settings(MEDIA_ROOT=self.enterContext(tempfile.TemporaryDirectory())))

    def command(self, name, payload, client=None):
        return (client or self.client).post(reverse("backoffice_home_command"),
                                            json.dumps({"command": name, "payload": payload}),
                                            content_type="application/json")

    def test_studio_carries_the_state_and_the_catalog(self):
        response = self.client.get(reverse("backoffice_home"))
        self.assertContains(response, 'id="home-state"')
        self.assertContains(response, 'id="home-catalog"')
        self.assertContains(response, "Saytda hozir oldingi bosh sahifa turibdi")
        self.assertIn("no-store", response["Cache-Control"])
        self.assertFalse(HomePageState.objects.exists())

    def test_save_preview_publish_round_trip(self):
        response = self.command("save", {"value": edited("Tahrirdan"), "revision": 0})
        self.assertEqual(response.status_code, 200, response.content)
        preview = self.client.get(reverse("backoffice_home_preview"))
        self.assertContains(preview, "Tahrirdan")
        self.assertContains(preview, "noindex")
        self.assertNotContains(preview, "home-blocks.js")
        self.assertNotContains(preview, self.owner.username)
        response = self.command("publish", {"revision": response.json()["revision"], "reason": "Sinov", "confirmed": True})
        self.assertEqual(response.json()["published"]["number"], 1)
        old = self.client.get(reverse("backoffice_home_preview"), {"version": 0})
        self.assertNotContains(old, "Tahrirdan")
        for bad in ("9", "x", "-1", "9" * 40):
            self.assertEqual(self.client.get(reverse("backoffice_home_preview"), {"version": bad}).status_code, 404)

    def test_empty_sourced_block_explains_itself_in_the_preview(self):
        self.assertContains(self.client.get(reverse("backoffice_home_preview")), "Ustozlar ro‘yxati bo‘sh.")

    def test_bad_requests_change_nothing(self):
        url = reverse("backoffice_home_command")
        for body in ("", "[]", "{", '{"command":"save"}', '{"command":"save","command":"save","payload":{}}',
                     json.dumps({"command": "drop", "payload": {}}), json.dumps({"command": [], "payload": {}}),
                     json.dumps({"command": "save", "payload": {"value": {}, "revision": 0, "extra": 1}}),
                     json.dumps({"command": "save", "payload": {"value": {}, "revision": 0}}), "[" * 5000):
            with self.subTest(body[:40]):
                response = self.client.post(url, body, content_type="application/json")
                self.assertEqual(response.status_code, 400)
                self.assertTrue(response.json()["error"]["message"])
        self.assertEqual(self.client.post(url, {"command": "save"}).status_code, 400)
        self.assertEqual(self.client.post(url, "x" * 200_001, content_type="application/json").status_code, 413)
        self.assertFalse(HomePageState.objects.exists())

    def test_stale_window_gets_a_conflict(self):
        self.command("save", {"value": edited("Bir"), "revision": 0})
        response = self.command("save", {"value": edited("Ikki"), "revision": 0})
        self.assertEqual((response.status_code, response.json()["error"]["code"]), (409, "stale"))

    def test_image_upload(self):
        response = self.client.post(reverse("backoffice_home_image"), {"image": picture(), "alt": "Ko'k rasm"})
        self.assertEqual(response.status_code, 201, response.content)
        item = HomePageImage.objects.get()
        self.assertEqual(response.json(), {"id": item.pk, "url": item.image.url, "alt": "Ko'k rasm"})
        self.assertTrue(item.image.storage.exists(item.image.name))
        self.assertEqual(self.client.post(reverse("backoffice_home_image"), {"alt": "Rasm"}).status_code, 400)
        self.assertEqual(HomePageImage.objects.count(), 1)

    def test_strangers_and_staff_are_kept_out(self):
        staff = get_user_model().objects.create_user("editor-staff", email="editor-staff@example.test", is_staff=True)
        for user in (None, staff):
            client = Client()
            if user:
                client.force_login(user)
            with self.subTest(user=user):
                self.assertEqual(client.get(reverse("backoffice_home")).status_code, 403 if user else 302)
                self.assertIn(client.get(reverse("backoffice_home_preview")).status_code, {302, 403})
                self.assertIn(self.command("save", {"value": edited(), "revision": 0}, client).status_code, {302, 403})
                self.assertIn(client.post(reverse("backoffice_home_image"), {"image": picture(), "alt": "Rasm"}).status_code,
                              {302, 403})
        self.assertFalse(HomePageState.objects.exists() or HomePageImage.objects.exists())

    def test_csrf_is_required_and_methods_are_fixed(self):
        strict = Client(enforce_csrf_checks=True)
        strict.force_login(self.owner)
        self.assertEqual(self.command("save", {"value": edited(), "revision": 0}, strict).status_code, 403)
        self.assertEqual(self.client.get(reverse("backoffice_home_command")).status_code, 405)
        self.assertEqual(self.client.post(reverse("backoffice_home_preview")).status_code, 405)

    def test_site_section_leads_to_the_editor(self):
        FeatureFlag.objects.update_or_create(slug="backoffice_unified_navigation", defaults={"enabled": True})
        self.assertContains(self.client.get(reverse("backoffice_workspace_site")), reverse("backoffice_home"))
        self.assertEqual(len(home_blocks.CATALOG), 15)
        self.assertFalse(HomePageVersion.objects.exists())
