from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from aicontrol.models import SystemAuditEvent
from bot.miniapp_security import policy_values
from core.models import OperationalSettings


class MiniAppRuntimeSettingsTests(TestCase):
    def setUp(self):
        users = get_user_model().objects
        self.owner = users.create_superuser("miniapp-policy-owner", email="policy@example.test", password="test-password")
        self.url = reverse("backoffice_runtime_settings")
        self.client.force_login(self.owner)
        self.events = SystemAuditEvent.objects.filter(action="settings.miniapp.update")

    def payload(self, **changes):
        response = self.client.get(self.url)
        version = response.context["miniapp_form"]["expected_version"].value()
        return {
            "form_name": "miniapp", "expected_version": version, "change_reason": "Sinov sozlamasi",
            "confirm_change": "on", "owner_password": "test-password",
            **changes,
        }

    def test_mutation_requires_confirmation_password_and_current_version(self):
        data = self.payload(miniapp_init_ttl_seconds=240)
        self.assertEqual(self.client.post(self.url, {**data, "confirm_change": ""}).status_code, 400)
        self.assertEqual(self.client.post(self.url, {**data, "owner_password": "wrong"}).status_code, 400)
        self.assertEqual(self.client.post(self.url, {**data, "miniapp_init_ttl_seconds": 901}).status_code, 400)
        self.assertEqual(self.client.post(self.url, {
            **data, "miniapp_absolute_seconds": 900, "miniapp_idle_seconds": 900,
        }).status_code, 400)
        self.assertFalse(self.events.exists())
        self.assertEqual(self.client.post(self.url, data).status_code, 302)
        self.assertEqual(policy_values()["miniapp_init_ttl_seconds"], 240)
        self.assertEqual(self.events.get().after["miniapp_init_ttl_seconds"], 240)
        self.assertEqual(self.client.post(self.url, data).status_code, 409)
        stable = OperationalSettings.objects.get().updated_at
        self.assertEqual(self.client.post(self.url, self.payload(miniapp_init_ttl_seconds=240)).status_code, 302)
        self.assertEqual(OperationalSettings.objects.get().updated_at, stable)
        self.assertEqual(self.events.count(), 1)

    def test_non_owner_cannot_change_policy(self):
        payload = self.payload(miniapp_init_ttl_seconds=240)
        staff = get_user_model().objects.create_user("miniapp-policy-staff", email="policy-staff@example.test", is_staff=True)
        self.client.force_login(staff)
        self.assertEqual(self.client.post(self.url, payload).status_code, 302)
        self.assertFalse(self.events.exists())
