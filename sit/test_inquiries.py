import uuid
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from django.contrib.auth import get_user_model
from django.db import connections
from django.test import Client, TestCase, TransactionTestCase, skipUnlessDBFeature
from django.urls import reverse
from django.utils import timezone

from bot.models import TelegramOutbox
from users.models import Notification

from .inquiry_service import submit_inquiry
from .models import SITInquiry, SITInquiryEvent, SITInquiryReply, University


class InquiryTests(TestCase):
    def setUp(self):
        users = get_user_model().objects
        self.requester = users.create_user(username="prospect", email="prospect@example.test", telegram_id=4321)
        self.other = users.create_user(username="other", email="other@example.test", is_staff=True)
        self.owner = users.create_superuser(username="sit-owner", email="sit-owner@example.test")
        self.university = University.objects.create(
            name="Istanbul sinov universiteti", short_name="ISU", city="Istanbul", is_published=True,
            application_help_enabled=True, source_url="https://example.test/", last_verified_on=timezone.localdate(),
        )
        self.url = reverse("sit:inquiry_create", args=[self.university.slug])
        self.client.force_login(self.requester)
        self.payload = {
            "goal": "Turk tilida magistratura dasturini izlayapman", "notice": "on",
            "channel": "account", "key": str(uuid.uuid4()),
        }

    def submit(self):
        self.assertEqual(self.client.post(self.url, self.payload).status_code, 302)
        return SITInquiry.objects.get()

    def test_duplicate_submit_and_retry_return_same_private_status(self):
        self.assertContains(self.client.get(self.url), "Murojaat yuborish")
        inquiry = self.submit()
        for key in (self.payload["key"], str(uuid.uuid4())):
            response = self.client.post(self.url, {**self.payload, "key": key})
            self.assertRedirects(response, inquiry.get_absolute_url(), fetch_redirect_response=False)
        self.assertEqual(SITInquiry.objects.count(), 1)
        self.assertEqual(SITInquiryEvent.objects.count(), 1)
        self.assertEqual(Notification.objects.filter(recipient=self.owner).count(), 1)
        self.assertEqual(self.client.post(self.url, {**self.payload, "goal": "Yangi maqsad"}).status_code, 409)
        self.assertIn("no-store", self.client.get(inquiry.get_absolute_url())["Cache-Control"])
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(inquiry.get_absolute_url()).status_code, 404)
        self.assertEqual(self.client.post(inquiry.get_absolute_url(), {"revision": 0}).status_code, 404)
        self.assertEqual(self.client.get(reverse("sit_backoffice:inquiries")).status_code, 302)
        owner_url = reverse("sit_backoffice:inquiry_detail", args=[inquiry.public_id])
        self.assertEqual(self.client.get(owner_url).status_code, 302)
        self.assertEqual(self.client.post(owner_url, {"revision": 0, "status": "contacted"}).status_code, 302)
        self.assertEqual(SITInquiryEvent.objects.count(), 1)

    def test_owner_updates_and_requester_withdraws_with_append_only_history(self):
        inquiry = self.submit()
        self.client.force_login(self.owner)
        queue_url = reverse("sit_backoffice:inquiries")
        owner_url = reverse("sit_backoffice:inquiry_detail", args=[inquiry.public_id])
        self.assertContains(self.client.get(queue_url), self.university.name)
        self.assertContains(self.client.get(owner_url), self.payload["goal"])
        self.assertEqual(self.client.post(owner_url, {
            "revision": 0, "status": "contacted", "reason": "progress", "reply": "Magistratura dasturi ochiq.",
        }).status_code, 302)
        self.assertEqual(Notification.objects.filter(recipient=self.requester).count(), 1)
        self.assertFalse(TelegramOutbox.objects.filter(notification__recipient=self.requester).exists())
        self.client.force_login(self.requester)
        self.assertContains(self.client.get(inquiry.get_absolute_url()), "Magistratura dasturi ochiq.")
        self.assertEqual(self.client.post(inquiry.get_absolute_url(), {"revision": 0}).status_code, 409)
        self.assertEqual(self.client.post(inquiry.get_absolute_url(), {"revision": 1}).status_code, 302)
        inquiry.refresh_from_db()
        self.assertEqual(inquiry.status, "cancelled")
        self.assertIsNotNone(inquiry.first_contacted_at)
        self.assertEqual(list(inquiry.events.values_list("reason_code", flat=True)),
                         ["submitted", "progress", "user_withdrawn"])
        self.requester.delete()
        inquiry.refresh_from_db()
        self.assertEqual(inquiry.goal, "")
        self.assertIsNone(inquiry.user_id)
        self.assertFalse(SITInquiryReply.objects.exists())

    def test_login_csrf_and_public_catalog_gate(self):
        anonymous = Client(enforce_csrf_checks=True)
        self.assertEqual(anonymous.get(self.url).status_code, 302)
        anonymous.force_login(self.requester)
        self.assertEqual(anonymous.post(self.url, self.payload).status_code, 403)
        self.assertEqual(self.client.post(self.url, {**self.payload, "notice": ""}).status_code, 400)
        University.objects.filter(pk=self.university.pk).update(is_published=False)
        self.assertEqual(self.client.post(self.url, self.payload).status_code, 404)
        self.assertFalse(SITInquiry.objects.exists())


@skipUnlessDBFeature("has_select_for_update")
class ConcurrentInquiryTests(TransactionTestCase):
    def test_parallel_first_requests_create_one_inquiry_and_one_notification(self):
        users = get_user_model().objects
        user = users.create_user(username="parallel-prospect", email="parallel@example.test")
        owner = users.create_superuser(username="parallel-owner", email="parallel-owner@example.test")
        university = University.objects.create(
            name="Parallel SIT university", short_name="PSU", city="Istanbul", is_published=True,
            application_help_enabled=True, source_url="https://example.test/", last_verified_on=timezone.localdate(),
        )
        start = Barrier(2)

        def send():
            try:
                start.wait(timeout=10)
                return submit_inquiry(
                    user=user, slug=university.slug, goal="Qabul shartlari haqida savol",
                    channel="account", key=uuid.uuid4(), notice_acknowledged=True,
                ).pk
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            submissions = [pool.submit(send) for _ in range(2)]
            self.assertEqual(len({submission.result(timeout=20) for submission in submissions}), 1)
        self.assertEqual(SITInquiry.objects.count(), 1)
        self.assertEqual(SITInquiryEvent.objects.count(), 1)
        self.assertEqual(Notification.objects.filter(recipient=owner).count(), 1)
