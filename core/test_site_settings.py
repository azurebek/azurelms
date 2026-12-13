from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from aicontrol.models import SystemAuditEvent
from core.backoffice_site_settings import revision
from frontend.models import SiteSettings
from frontend.payment_details import configured_payment


class SiteSettingsEditorTests(TestCase):
    def setUp(self):
        users = get_user_model()
        self.owner = users.objects.create_superuser("site-owner", email="owner@example.test")
        self.staff = users.objects.create_user("site-staff", email="staff@example.test", is_staff=True)
        self.url = reverse("backoffice_site_settings")
        self.data = {
            "revision": revision(SiteSettings.current(), self.owner),
            "contact_phone": "+998 90 555 12 99", "contact_email": "support@example.test",
            "payment_card_number": "8600111122223333", "payment_card_holder": "Sinov Qabul",
            "payment_provider_label": "Sinov bank", "payment_instruction": "Chek rasmini yuklang.",
            "reason": "Yangi rekvizit", "confirm": "on",
        }

    def test_only_owner_may_read_or_write_and_get_never_creates_settings(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(self.url).status_code, 302)
        self.assertEqual(self.client.post(self.url, self.data).status_code, 302)
        self.client.force_login(self.owner)
        response = self.client.get(self.url)
        self.assertContains(response, "Aloqa va to‘lov rekvizitlari")
        self.assertContains(response, "css/form-controls.css")
        self.assertContains(response, 'class="bo-form"')
        self.assertContains(response, 'for="id_payment_card_number"')
        self.assertContains(response, 'id="id_payment_card_number_helptext"')
        self.assertContains(response, 'class="bo-editor-save"')
        self.assertIn("no-store", response.headers["Cache-Control"])
        self.assertFalse(SiteSettings.objects.exists())

    def test_save_audit_noop_and_stale(self):
        self.client.force_login(self.owner)
        self.assertRedirects(self.client.post(self.url, self.data), self.url)
        site = SiteSettings.current()
        self.assertEqual(configured_payment(site).number, "8600 1111 2222 3333")
        self.assertEqual(site.public_contact_email, "support@example.test")
        audit = SystemAuditEvent.objects.get(action="site.contacts_payment.update")
        self.assertNotIn("8600", str(audit.after))
        self.assertEqual(audit.reason, self.data["reason"])
        self.assertEqual(self.client.post(self.url, self.data).status_code, 409)
        self.data["revision"] = revision(site, self.owner)
        self.assertRedirects(self.client.post(self.url, self.data), self.url)
        self.assertEqual(SystemAuditEvent.objects.filter(action=audit.action).count(), 1)

    def test_rejects_sample_invalid_or_missing_confirmation(self):
        self.client.force_login(self.owner)
        for values in ({"payment_card_number": "8600-1234-5678-9012"}, {"payment_card_number": "broken"},
                       {"payment_card_holder": ""}, {"confirm": ""}, {"reason": " "}):
            with self.subTest(values=values):
                self.assertEqual(self.client.post(self.url, self.data | values).status_code, 400)
        self.assertFalse(SiteSettings.objects.exists())
