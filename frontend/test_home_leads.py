"""Bosh sahifadagi ariza formasi: ochiq yuborish, takror, himoya va xizmat qoidalari."""
from unittest.mock import patch

from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.test import Client, SimpleTestCase
from django.urls import reverse

from aicontrol.models import FeatureFlag, SystemAuditEvent
from bot.models import TelegramOutbox
from courses.models import Course
from core.models import OperationalSettings
from frontend import home_blocks, home_page, lead_service
from frontend.a11y_probe import probe
from frontend.models import HomeLead
from frontend.test_home_blocks import ServiceCase, block
from users.models import CustomUser, Notification

PHONE = "+998901234567"


class PhoneTests(SimpleTestCase):
    def test_numbers_are_normalised_and_nonsense_is_rejected(self):
        for raw in ("90 123 45 67", "+998 90 123-45-67", "998901234567", " (90) 123.45.67 "):
            self.assertEqual(lead_service.clean_phone(raw), PHONE, raw)
        self.assertEqual(lead_service.clean_phone("+90 500 000 00 04"), "+905000000004")
        for raw in ("", None, "12345", "+998 90 123", "9" * 20, "901234567a", "٩٠١٢٣٤٥٦٧", "+998 90 123 45 67 8"):
            self.assertEqual(lead_service.clean_phone(raw), "", raw)


class LeadCase(ServiceCase):
    def setUp(self):
        super().setUp()
        for slug in ("frontend_v1_public", home_page.FLAG, "auth_throttle_enforcement"):
            FeatureFlag.objects.update_or_create(slug=slug, defaults={"enabled": True})
        self.course = Course.objects.create(title="Turk tili A1", description="x", is_active=True)
        self.url = reverse("home_lead")

    def send(self, client=None, **data):
        return (client or self.client).post(
            self.url, {"name": "Nargiza", "phone": "90 123 45 67", "course": str(self.course.pk), "website": "", **data})


class PublicFormTests(LeadCase):
    def test_a_visitor_leaves_a_lead_and_the_owner_is_told_without_personal_data(self):
        page = self.client.get(reverse("home")).content.decode()
        self.assertIn('id="ariza"', page)
        self.assertIn('href="#ariza"', page)  # bosh qismdagi tugma formaga olib boradi
        self.assertEqual(probe(page), [])
        response = self.send()
        self.assertRedirects(response, "/?ariza=yuborildi#ariza")
        lead = HomeLead.objects.get()
        self.assertEqual((lead.name, lead.phone, lead.course, lead.course_label, lead.status, lead.notice_version),
                         ("Nargiza", PHONE, self.course, "Turk tili A1", "new", "lead-v1"))
        notice = Notification.objects.get(recipient=self.owner)
        self.assertIn(str(lead.public_id), notice.url)
        outgoing = " ".join([notice.title, notice.message, notice.url, *map(str, TelegramOutbox.objects.values_list())])
        for private in ("Nargiza", PHONE, "1234567"):
            self.assertNotIn(private, outgoing)
        sent = self.client.get("/?ariza=yuborildi").content.decode()
        self.assertIn("arizangiz qabul qilindi", sent)
        self.assertNotIn('name="phone"', sent)

    def test_repeating_the_same_request_keeps_one_new_lead(self):
        for _ in range(3):
            self.assertEqual(self.send().status_code, 302)
        self.assertEqual((HomeLead.objects.count(), Notification.objects.count()), (1, 1))
        self.send(course="")  # boshqa tanlov — boshqa ariza
        self.assertEqual(HomeLead.objects.count(), 2)
        with self.assertRaises(IntegrityError), transaction.atomic():  # poyga holatini baza ushlaydi
            HomeLead.objects.create(name="x", phone=PHONE, course_label="Turk tili A1", notice_version="x")
        HomeLead.objects.update(status="declined")
        self.send()  # yopilgandan keyin qayta yozsa yangi ariza bo'ladi
        self.assertEqual(HomeLead.objects.filter(status="new").count(), 1)

    def test_mistakes_come_back_with_the_typed_text_and_store_nothing(self):
        hidden = Course.objects.create(title="Yopiq kurs", description="x", is_active=False)
        cases = ({"name": " "}, {"name": "123"}, {"name": "x" * 81}, {"phone": "123"}, {"course": "abc"},
                 {"course": str(hidden.pk)}, {"name": "<script>alert(1)</script>", "phone": ""})
        for data in cases:
            with self.subTest(data):
                response = self.send(**data)
                self.assertEqual(response.status_code, 400)
                html = response.content.decode()
                self.assertIn("aria-invalid", html)
                self.assertNotIn("<script>alert", html)
                self.assertEqual(probe(html), [])
        self.assertIn('value="Nargiza"', self.send(phone="1").content.decode())
        self.assertFalse(HomeLead.objects.exists())

    def test_the_error_page_is_private_and_not_indexed(self):
        response = self.send(phone="1")
        self.assertIn("no-store", response["Cache-Control"])
        self.assertIn("noindex", response.content.decode() + response.get("X-Robots-Tag", ""))

    def test_a_filled_trap_is_dropped_silently_and_the_address_limit_holds(self):
        self.assertRedirects(self.send(website="http://spam.test"), "/?ariza=yuborildi#ariza")
        self.assertFalse(HomeLead.objects.exists())
        row = OperationalSettings.load()
        row.auth_register_attempt_ip_limit = 2
        row.save()
        for number in range(2):
            self.assertEqual(self.send(phone=f"90 123 45 0{number}").status_code, 302)
        response = self.send(phone="90 123 45 09")
        self.assertEqual(response.status_code, 429)
        self.assertIn("Retry-After", response)
        self.assertEqual(HomeLead.objects.count(), 2)

    def test_csrf_methods_and_a_closed_form(self):
        self.assertEqual(self.send(Client(enforce_csrf_checks=True)).status_code, 403)
        self.assertRedirects(self.client.get(self.url), "/#ariza")
        self.assertEqual(self.client.put(self.url).status_code, 405)

        value = home_blocks.defaults()
        block(value, "lead")["visible"] = False
        block(value, "hero")["fields"]["link"] = "courses"
        self.publish(value)
        self.assertRedirects(self.send(), "/")
        FeatureFlag.objects.filter(slug=home_page.FLAG).update(enabled=False)
        self.assertRedirects(self.send(), "/")
        self.assertFalse(HomeLead.objects.exists())

    def test_links_to_a_hidden_form_fall_back_to_courses(self):
        value = home_blocks.defaults()
        block(value, "lead")["visible"] = False
        hero = home_page.project(value)[0]
        self.assertEqual(hero["href"], reverse("courses"))


class LeadServiceTests(LeadCase):
    def setUp(self):
        super().setUp()
        self.lead, _ = lead_service.submit(name="Nargiza", phone=PHONE, course=self.course)

    def change(self, actor=None, **data):
        return lead_service.update(actor or self.owner, **{"public_id": self.lead.public_id, "revision": 0, "note": "", **data})

    def test_status_and_note_are_saved_together_and_audited_without_personal_data(self):
        lead = self.change(status="contacted", note=" Kechqurun qulay ")
        self.assertEqual((lead.status, lead.note, lead.revision), ("contacted", "Kechqurun qulay", 1))
        first = lead.contacted_at
        self.assertIsNotNone(first)
        lead = self.change(status="joined", note="Kechqurun qulay", revision=1)
        self.assertEqual(lead.contacted_at, first)
        self.change(note="Faqat eslatma", revision=2)
        events = SystemAuditEvent.objects.filter(action="home_lead.status")
        self.assertEqual(events.count(), 2)
        for event in events:
            text = f"{event.target_label} {event.before} {event.after} {event.reason}"
            self.assertNotIn("Nargiza", text)
            self.assertNotIn(PHONE, text)
            self.assertNotIn("Kechqurun", text)

    def test_stale_unknown_and_invalid_changes_are_refused(self):
        self.change(note="Birinchi")
        for data, status in (({"note": "Eski oyna"}, 409), ({"revision": 1, "status": "new"}, 400),
                             ({"revision": 1, "status": "paid"}, 400), ({"revision": 1, "note": "x" * 1001}, 400)):
            with self.subTest(data), self.assertRaises(lead_service.LeadError) as caught:
                self.change(**data)
            self.assertEqual(caught.exception.status, status)
        self.lead.refresh_from_db()
        self.assertEqual((self.lead.note, self.lead.status), ("Birinchi", "new"))
        self.assertEqual(self.change(revision=1, note="Birinchi").revision, 1)  # o'zgarish yo'q — yozuv ham yo'q

    def test_only_permitted_people_change_and_only_the_owner_deletes(self):
        from django.contrib.auth.models import Permission

        staff = CustomUser.objects.create_user("lead-staff", email="lead-staff@example.test", is_staff=True)
        with self.assertRaises(PermissionDenied):
            self.change(staff)
        staff.user_permissions.add(Permission.objects.get(codename="learner_pii_view"))
        staff = CustomUser.objects.get(pk=staff.pk)
        self.assertEqual(self.change(staff, status="waiting").status, "waiting")
        with self.assertRaises(PermissionDenied):
            lead_service.delete(staff, public_id=self.lead.public_id, revision=1)
        lead_service.delete(self.owner, public_id=self.lead.public_id, revision=1)
        self.assertFalse(HomeLead.objects.exists())
        self.assertFalse(Notification.objects.filter(external_key__startswith="home-lead-").exists())
        self.assertNotIn("Nargiza", str(SystemAuditEvent.objects.values_list()))

    def test_audit_failure_keeps_the_old_state(self):
        with patch.object(lead_service, "record_audit_event", side_effect=RuntimeError), self.assertRaises(RuntimeError):
            self.change(status="joined")
        self.lead.refresh_from_db()
        self.assertEqual((self.lead.status, self.lead.revision), ("new", 0))

    def test_the_choice_survives_a_deleted_course(self):
        self.course.delete()
        self.lead.refresh_from_db()
        self.assertEqual((self.lead.course, self.lead.course_label), (None, "Turk tili A1"))
