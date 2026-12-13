from unittest.mock import patch

from aicontrol.models import FeatureFlag, SystemAuditEvent
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils.html import escape

from core.landing_changes import snapshot, state_digest
from core.landing_forms import LANDING_SECTIONS
from frontend.models import LandingPage, LandingProcessStep, LandingRevision


class BackofficeLandingEditorTests(TestCase):
    def setUp(self):
        users = get_user_model()
        self.owner = users.objects.create_superuser("landing-owner", email="landing-owner@example.test")
        self.staff = users.objects.create_user("landing-staff", email="landing-staff@example.test", is_staff=True)
        self.landing = LandingPage.load()
        self.landing.hero_background_image = "existing/shared.png"
        self.landing.save(update_fields=["hero_background_image"])
        LandingProcessStep.objects.all().delete()
        self.step = LandingProcessStep.objects.create(title="Boshlash", description="Dastlabki qadam", order=10)
        self.url = reverse("backoffice_landing")

    def payload(self, **overrides):
        rows = list(LandingProcessStep.objects.order_by("order", "pk"))
        data = {name: getattr(self.landing, name) for section in LANDING_SECTIONS for name in section["fields"]}
        data.update({
            "base": state_digest(snapshot(self.landing, rows), self.owner),
            "renderer": "legacy", "change_reason": "Bosh sahifa yangilandi", "confirm_change": "on",
            "steps-TOTAL_FORMS": len(rows) + 1, "steps-INITIAL_FORMS": len(rows),
        })
        for index, row in enumerate(rows):
            for field in ("title", "description", "order", "icon_class"):
                data[f"steps-{index}-{field}"] = getattr(row, field)
            data[f"steps-{index}-id"] = row.pk
            if row.is_visible:
                data[f"steps-{index}-is_visible"] = "on"
        # Browser submits the untouched last form with its original defaults.
        i = len(rows)
        data.update({f"steps-{i}-order": "0", f"steps-{i}-is_visible": "on",
                     f"steps-{i}-icon_class": "bi bi-person-plus"})
        return data | overrides

    def preview(self, data):
        response = self.client.post(self.url, data | {"action": "preview"})
        self.assertEqual(response.status_code, 200, response.context["form"].errors)
        self.assertTrue(response.context["preview"]["key"])
        return response.context["preview"]

    def persist(self, data):
        preview = self.preview(data)
        return self.client.post(self.url, data | {"action": "publish", "preview_key": preview["key"]})

    def test_owner_only_and_get_does_not_create_row(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(self.url).status_code, 302)
        self.assertEqual(self.client.post(self.url, self.payload(action="preview")).status_code, 302)
        LandingPage.objects.all().delete()
        self.client.force_login(self.owner)
        response = self.client.get(self.url)
        self.assertContains(response, "Saqlashdan oldin ko‘rish")
        self.assertIn("no-store", response.headers["Cache-Control"])
        self.assertFalse(LandingPage.objects.exists())

    def test_preview_has_no_writes_and_requires_intact_proposal_at_publish(self):
        self.client.force_login(self.owner)
        payload = self.payload(hero_title_start="Yagona sarlavha", renderer="v1")
        proof = self.preview(payload)
        self.assertIn("Yagona sarlavha", proof["document"])
        self.assertEqual(LandingPage.current().hero_title_start, self.landing.hero_title_start)
        self.assertFalse(LandingRevision.objects.exists())
        self.assertFalse(SystemAuditEvent.objects.exists())
        self.assertEqual(self.client.post(self.url, payload | {"action": "publish"}).status_code, 409)
        changed = payload | {"action": "publish", "preview_key": proof["key"], "hero_title_start": "Keyin almashtirildi"}
        self.assertEqual(self.client.post(self.url, changed).status_code, 409)
        for field in ("change_reason", "confirm_change"):
            self.assertEqual(self.client.post(self.url, payload | {"action": "publish", "preview_key": proof["key"], field: ""}).status_code, 400)
        LandingPage.objects.update(hero_title_start="Boshqa saqlangan qiymat")
        self.assertEqual(self.client.post(self.url, payload | {"action": "publish", "preview_key": proof["key"]}).status_code, 409)

    def test_calm_preview_renders_the_proposed_links_before_publication(self):
        self.client.force_login(self.owner)
        proof = self.preview(self.payload(renderer="calm", courses_cta_label="Kursni tanlash"))
        self.assertIn('data-calm-page="landing"', proof["document"])
        self.assertIn('href="#kurslar">Kursni tanlash', proof["document"])

    def test_visible_order_and_cta_destinations_in_all_renderers(self):
        self.client.force_login(self.owner)
        data = self.payload(hero_title_highlight="BENZERSIZ-XYZ",
                            courses_cta_label="Darajamga mos kursni topish", about_cta_label="Biz bilan tanishing",
                            hero_primary_label="Hisob ochish", hero_secondary_label="Darajalarni solishtirish")
        data.update({"steps-1-title": "Birinchi qadam", "steps-1-description": "Qadam tavsifi", "steps-1-order": "1"})
        self.assertRedirects(self.persist(data), self.url)
        self.assertEqual(SystemAuditEvent.objects.get(action="landing.update").actor_id, self.owner.pk)
        self.assertEqual(LandingProcessStep.objects.count(), 2)
        self.client.logout()
        for v1, editorial, calm in ((False, False, False), (True, False, False), (True, True, False), (True, True, True)):
            FeatureFlag.objects.update_or_create(slug="platform_calm_v1", defaults={"enabled": calm})
            FeatureFlag.objects.update_or_create(slug="frontend_v1_public", defaults={"enabled": v1})
            FeatureFlag.objects.update_or_create(slug="public_editorial_v1", defaults={"enabled": editorial})
            response = self.client.get("/")
            self.assertContains(response, "BENZERSIZ-XYZ")
            rendered = response.content.decode()
            self.assertLess(rendered.index("Birinchi qadam"), rendered.index("Dastlabki qadam"))
            if v1:
                destination = "#kurslar" if calm else reverse("courses")
                self.assertContains(response, f'href="{destination}">Darajamga mos kursni topish')
                self.assertContains(response, f'href="{reverse("about")}">Biz bilan tanishing')
            else:
                self.assertContains(response, 'href="#path"')
                self.assertContains(response, "Darajalarni solishtirish")

    def test_rollback_restores_before_and_keeps_other_sections(self):
        self.client.force_login(self.owner)
        former = self.landing.hero_title_start
        data = self.payload(hero_title_start="Yangi")
        data.pop("steps-0-is_visible")
        self.assertRedirects(self.persist(data), self.url)
        row = LandingRevision.objects.get()
        self.step.refresh_from_db()
        self.assertFalse(self.step.is_visible)
        self.assertIn(escape(self.landing.how_it_works_step_one_title), self.preview(
            self.payload(hero_title_start="Yangi", base=state_digest(
                snapshot(LandingPage.current(), [self.step]), self.owner)))["document"])
        restore = {"revision": row.pk, "action": "preview_rollback", "renderer": "editorial",
                   "base": state_digest(snapshot(LandingPage.current(), [self.step]), self.owner)}
        response = self.client.post(self.url, restore)
        self.assertEqual(response.status_code, 200)
        self.assertIn(former, response.context["preview"]["document"])
        self.assertRedirects(self.client.post(self.url, restore | {
            "action": "rollback", "preview_key": response.context["preview"]["key"],
            "change_reason": "Oldingi tartib", "confirm_change": "on",
        }), self.url)
        self.step.refresh_from_db()
        self.assertTrue(self.step.is_visible)
        self.assertEqual(LandingPage.current().hero_title_start, former)
        self.assertEqual(LandingPage.current().hero_background_image.name, "existing/shared.png")
        self.assertEqual(LandingRevision.objects.count(), 2)
        self.assertTrue(SystemAuditEvent.objects.filter(action="landing.rollback").exists())

    def test_noop_writes_nothing_and_failed_audit_rolls_back(self):
        self.client.force_login(self.owner)
        self.assertRedirects(self.persist(self.payload()), self.url)
        self.assertFalse(LandingRevision.objects.exists())
        with patch("core.landing_changes.record_audit_event", side_effect=RuntimeError("audit failure")):
            with self.assertRaises(RuntimeError):
                self.persist(self.payload(hero_title_start="Saqlanmasin"))
        self.assertFalse(LandingRevision.objects.exists())
        self.assertEqual(LandingPage.current().hero_title_start, self.landing.hero_title_start)
