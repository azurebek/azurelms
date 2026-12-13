import tempfile
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from aicontrol.models import FeatureFlag, SystemAuditEvent
from core.landing_media_service import digest, media_snapshot
from frontend.models import LandingPage, LandingRevision, SiteSettings


def picture(color="blue"):
    output = BytesIO()
    Image.new("RGB", (4, 3), color=color).save(output, "PNG")
    return SimpleUploadedFile("hero.png", output.getvalue(), content_type="image/png")


class HeroMediaTests(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_superuser("hero-owner", email="hero-owner@example.test")
        self.client.force_login(self.owner)
        self.url = reverse("backoffice_landing_media")
        media = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(self.settings(MEDIA_ROOT=media))
        self.media = Path(media)

    def data(self, operation="image", target="media", **kwargs):
        return {
            "base": digest(self.owner, media_snapshot(LandingPage.current(), target)),
            "operation": operation,
            "change_reason": "Faylni tekshirdim",
            "confirm_change": "on",
        } | kwargs

    def preview(self, data, file=None):
        response = self.client.post(self.url, data | {"action": "preview"} | ({"upload": file} if file else {}),
                                    HTTP_ACCEPT="application/json")
        self.assertEqual(response.status_code, 200, response.content)
        return response.json()["key"]

    def publish(self, data, key, file=None):
        return self.client.post(self.url, data | {"action": "publish", "preview_key": key}
                                | ({"upload": file} if file else {}))

    def test_preview_validation_and_actual_renderer_readback(self):
        data = self.data()
        proof = self.preview(data, picture())
        self.assertFalse(LandingPage.objects.exists())
        self.assertFalse(LandingRevision.objects.exists())
        self.assertFalse(list(self.media.rglob("*.png")))
        self.assertEqual(self.publish(data, proof, picture("red")).status_code, 409)
        self.assertRedirects(self.publish(data, proof, picture()), self.url)
        page = LandingPage.current()
        self.assertTrue(page.hero_image.storage.exists(page.hero_image.name))
        self.assertEqual(LandingRevision.objects.get().kind, "media")
        current = self.data()
        self.assertRedirects(self.publish(current, self.preview(current, picture()), picture()), self.url)
        self.assertEqual(LandingRevision.objects.count(), 1)
        self.client.logout()
        for v1, editorial, calm in ((False, False, False), (True, False, False), (True, True, False), (True, True, True)):
            FeatureFlag.objects.update_or_create(slug="platform_calm_v1", defaults={"enabled": calm})
            FeatureFlag.objects.update_or_create(slug="frontend_v1_public", defaults={"enabled": v1})
            FeatureFlag.objects.update_or_create(slug="public_editorial_v1", defaults={"enabled": editorial})
            result = self.client.get("/")
            if v1:
                self.assertContains(result, page.hero_image.url)
            else:
                self.assertNotContains(result, page.hero_image.url)

    def test_remove_and_restore_keep_files_consumed_elsewhere(self):
        data = self.data()
        self.assertRedirects(self.publish(data, self.preview(data, picture()), picture()), self.url)
        image = LandingPage.current().hero_image
        SiteSettings.objects.create(logo_image=image.name)
        remove = self.data("remove")
        self.assertRedirects(self.publish(remove, self.preview(remove)), self.url)
        self.assertFalse(LandingPage.current().hero_image)
        self.assertTrue(image.storage.exists(image.name))
        undo = self.data("restore", previous=LandingRevision.objects.latest("pk").pk)
        self.assertRedirects(self.publish(undo, self.preview(undo)), self.url)
        self.assertEqual(LandingPage.current().hero_image.name, image.name)

    def test_background_transparency_and_history_are_independent_of_side_media(self):
        side = self.data()
        self.assertRedirects(self.publish(side, self.preview(side, picture()), picture()), self.url)
        side_image = LandingPage.current().hero_image.name
        side_revision = LandingRevision.objects.get()
        self.url += "?target=background"
        data = self.data(target="background", transparency=40)
        for invalid in (-1, 101):
            response = self.client.post(self.url, data | {"action": "preview", "upload": picture(), "transparency": invalid})
            self.assertEqual(response.status_code, 400)
        proof = self.preview(data, picture("red"))
        self.assertEqual(self.publish(data | {"transparency": 75}, proof, picture("red")).status_code, 409)
        self.assertRedirects(self.publish(data, proof, picture("red")), self.url)
        page = LandingPage.current()
        background = page.hero_background_image.name
        self.assertTrue(background)
        self.assertEqual(page.hero_background_transparency, 40)
        self.assertEqual(page.hero_image.name, side_image)
        self.assertEqual(self.publish(data, proof, picture("red")).status_code, 409)
        wrong = self.data("restore", target="background", previous=side_revision.pk, transparency=40)
        self.assertEqual(self.client.post(self.url, wrong | {"action": "preview"}).status_code, 400)
        for value in (0, 100):
            adjust = self.data("adjust", target="background", transparency=value)
            self.assertRedirects(self.publish(adjust, self.preview(adjust)), self.url)
            self.assertEqual(LandingPage.current().hero_background_transparency, value)
            self.assertEqual(LandingPage.current().hero_background_image.name, background)
        remove = self.data("remove", target="background", transparency=100)
        self.assertRedirects(self.publish(remove, self.preview(remove)), self.url)
        self.assertFalse(LandingPage.current().hero_background_image)
        restore = self.data("restore", target="background", previous=LandingRevision.objects.latest("pk").pk,
                            transparency=25)
        self.assertRedirects(self.publish(restore, self.preview(restore)), self.url)
        page = LandingPage.current()
        self.assertEqual(page.hero_background_transparency, 100)
        self.assertEqual(page.hero_background_image.name, background)
        self.assertEqual(page.hero_image.name, side_image)

    def test_background_is_scoped_to_home_hero_in_each_renderer(self):
        page = LandingPage.load()
        page.hero_background_video = "landing/background.webm"
        page.hero_background_transparency = 37
        page.save()
        self.client.logout()
        for v1, editorial, calm in ((False, False, False), (True, False, False), (True, True, False), (True, True, True)):
            for slug, enabled in (("frontend_v1_public", v1), ("public_editorial_v1", editorial), ("platform_calm_v1", calm)):
                FeatureFlag.objects.update_or_create(slug=slug, defaults={"enabled": enabled})
            result = self.client.get("/")
            self.assertContains(result, page.hero_background_video.url, count=1)
            self.assertContains(result, "--hero-transparency: 37%")
            self.assertContains(result, "muted loop playsinline")
            self.assertContains(result, "hero-background.js")
            self.assertNotContains(self.client.get(reverse("about")), "hero-backdrop")

    def test_rejects_unsafe_mismatched_oversized_and_staff_uploads(self):
        data = self.data(action="preview")
        invalid = [
            ("image", SimpleUploadedFile("x.png", b"<svg/>", content_type="image/png")),
            ("image", SimpleUploadedFile("x.png", b"\x89PNG\r\n\x1a\n", content_type="image/png")),
            ("video", SimpleUploadedFile("x.mp4", b"a" * (20 * 1024**2 + 1), content_type="video/mp4")),
            ("video", SimpleUploadedFile("x.webm", b"<svg/>", content_type="video/webm")),
        ]
        for operation, file in invalid:
            with self.subTest(file=file.name):
                data_with_file = data | {"operation": operation, "upload": file}
                self.assertEqual(self.client.post(self.url, data_with_file).status_code, 400)
        staff = get_user_model().objects.create_user("hero-staff", email="hero-staff@example.test", is_staff=True)
        self.client.force_login(staff)
        self.assertEqual(self.client.post(self.url, data | {"upload": picture()}).status_code, 302)
        self.assertFalse(LandingPage.objects.exists())

    def test_audit_failure_cleans_just_new_blob(self):
        data = self.data()
        proof = self.preview(data, picture())
        with patch("core.landing_media_service.record_audit_event", side_effect=RuntimeError("audit")):
            with self.assertRaises(RuntimeError):
                self.publish(data, proof, picture())
        self.assertFalse(LandingPage.objects.exists())
        self.assertFalse(SystemAuditEvent.objects.exists())
        self.assertFalse(list(self.media.rglob("*.png")))
