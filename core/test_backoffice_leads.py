"""Boshqaruvdagi arizalar sahifasi: ro'yxat, holat, eslatma, o'chirish va ruxsat."""
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.db import connection
from django.test import Client, TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from core.backoffice_leads import new_lead_count
from frontend.a11y_probe import probe
from frontend.lead_service import submit
from frontend.models import HomeLead


class LeadInboxTests(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_superuser("lead-owner", email="lead-owner@example.test")
        self.lead, _ = submit(name="Nargiza Ergasheva", phone="+998901234567")
        self.url = reverse("backoffice_leads")
        self.client.force_login(self.owner)

    def post(self, client=None, **data):
        return (client or self.client).post(self.url, {
            "lead": self.lead.public_id, "revision": 0, "tab": "open", "note": "", "action": "", **data})

    def test_the_page_shows_the_lead_and_is_private(self):
        response = self.client.get(self.url)
        html = response.content.decode()
        self.assertContains(response, "Nargiza Ergasheva")
        self.assertIn('href="tel:+998901234567"', html)
        self.assertIn("+998 90 123 45 67", html)
        self.assertIn("no-store", response["Cache-Control"])
        self.assertIn("Ariza formasi hozir saytda ochiq emas", html)
        self.assertEqual(probe(html), [])
        self.assertNotIn("data-chosen", html)  # telefonda avval ro'yxat ko'rinadi
        self.assertIn("data-chosen", self.client.get(f"{self.url}?ariza={self.lead.public_id}").content.decode())

    def test_contacting_keeps_the_lead_open_and_closing_returns_to_the_list(self):
        response = self.post(action="contacted", note="Ertaga qo‘ng‘iroq")
        self.assertRedirects(response, f"{self.url}?tab=open&ariza={self.lead.public_id}")
        response = self.post(action="joined", note="Ertaga qo‘ng‘iroq", revision=1)
        self.assertRedirects(response, f"{self.url}?tab=open")
        self.assertContains(self.client.get(self.url), "Hamma arizaga javob berilgan")
        self.assertContains(self.client.get(f"{self.url}?tab=closed"), "Ertaga qo‘ng‘iroq")

    def test_a_stale_window_gets_a_conflict_and_keeps_the_typed_note(self):
        self.post(action="waiting")
        response = self.post(action="spam", note="Yozib qo‘ygan matnim")
        self.assertContains(response, "Yozib qo‘ygan matnim", status_code=409)
        self.assertContains(response, "boshqa oynada", status_code=409)
        self.lead.refresh_from_db()
        self.assertEqual((self.lead.status, self.lead.note), ("waiting", ""))

    def test_a_conflict_also_shows_the_note_saved_in_the_other_window(self):
        self.post(note="Hamkasb yozgan eslatma")
        response = self.post(note="Mening matnim")
        self.assertContains(response, "Hamkasb yozgan eslatma", status_code=409)
        self.assertContains(response, "Mening matnim", status_code=409)

    def test_delete_needs_confirmation(self):
        self.assertEqual(self.post(action="delete").status_code, 400)
        self.assertTrue(HomeLead.objects.exists())
        self.assertRedirects(self.post(action="delete", confirmed="on"), f"{self.url}?tab=open")
        self.assertFalse(HomeLead.objects.exists())

    def test_broken_requests_change_nothing(self):
        for data in ({"lead": "x"}, {"revision": "-1"}, {"revision": "x"}, {"action": "new"}, {"action": "paid"}):
            with self.subTest(data):
                self.assertEqual(self.post(**data).status_code, 400)
        self.assertEqual(self.post(lead=uuid4()).status_code, 404)
        self.assertEqual(self.client.get(f"{self.url}?ariza={uuid4()}").status_code, 404)
        self.assertEqual(self.client.get(f"{self.url}?tab=x").status_code, 400)
        self.assertEqual(HomeLead.objects.get().status, "new")

    def test_access_follows_the_learner_data_permission(self):
        users = get_user_model().objects
        staff = users.create_user("lead-staff", email="s@example.test", is_staff=True)
        self.assertIsNone(new_lead_count(staff))
        for user in (staff, users.create_user("lead-learner", email="l@example.test")):
            client = Client()
            client.force_login(user)
            self.assertEqual((client.get(self.url).status_code, self.post(client, action="spam").status_code), (403, 403))
        self.assertEqual(Client().get(self.url).status_code, 302)

        staff.user_permissions.add(Permission.objects.get(codename="learner_pii_view"))
        client = Client()
        client.force_login(staff)
        self.assertNotContains(client.get(self.url), "butunlay o‘chirish")
        self.assertEqual(self.post(client, action="delete", confirmed="on").status_code, 403)
        self.assertEqual(self.post(client, action="contacted").status_code, 302)
        strict = Client(enforce_csrf_checks=True)
        strict.force_login(self.owner)
        self.assertEqual(self.post(strict, action="spam", revision=1).status_code, 403)

    def test_query_count_does_not_grow_with_leads(self):
        self.client.get(self.url)
        with CaptureQueriesContext(connection) as few:
            self.client.get(self.url)
        for number in range(10):
            submit(name="Yana", phone=f"+9989012345{number:02d}")
        with self.assertNumQueries(len(few)):
            self.client.get(self.url)

    def test_the_desk_and_the_section_lead_here(self):
        from core.flags import set_flag

        for flag in ("backoffice_unified_navigation", "backoffice_course_workspace"):
            set_flag(flag, enabled=True, reason="Sinov")
        for calm in (False, True):
            set_flag("platform_calm_v1", enabled=calm, reason="Sinov")
            with self.subTest(calm=calm):
                self.assertContains(self.client.get(reverse("backoffice_workspace_home")), self.url)
                self.assertContains(self.client.get(self.url), 'aria-current="page">Arizalar')
