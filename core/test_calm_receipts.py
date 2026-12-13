"""DESIGN-02: cheklar navbati bittadan ko'rsatiladi; qaror yo'li va ruxsat o'zgarmaydi."""
from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from cohorts.models import Cohort, Enrollment, PaymentReceipt
from core.flags import set_flag
from courses.models import Course


@override_settings(GEMINI_API_KEY='', TELEGRAM_BOT_TOKEN='')
class CalmReceiptQueueTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.owner = User.objects.create_user('queue-owner', 'queue-owner@example.test', is_staff=True, is_superuser=True)
        cls.teacher = User.objects.create_user('queue-teacher', 'queue-teacher@example.test', is_staff=True)
        course = Course.objects.create(title='Navbat kursi', instructor=cls.teacher)
        cohort = Cohort.objects.create(course=course, name='Navbat guruhi', start_date=date(2026, 10, 1))
        cls.receipts = []
        for index, name in enumerate(('Birinchi', 'Ikkinchi', 'Uchinchi')):
            student = User.objects.create_user(f'queue-{index}', f'queue-{index}@example.test', first_name=name)
            enrollment = Enrollment.objects.create(student=student, cohort=cohort, status='pending')
            cls.receipts.append(PaymentReceipt.objects.create(enrollment=enrollment, amount=100000 + index))

    def setUp(self):
        self.client.force_login(self.owner)
        self.url = reverse('backoffice_receipts')

    def test_flag_off_keeps_the_list_template(self):
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'backoffice/receipts.html')
        self.assertTemplateNotUsed(response, 'frontend_v1/calm/backoffice/receipts.html')
        self.assertNotIn('queue_receipt', response.context)

    def test_queue_shows_one_receipt_with_pager_and_the_canonical_form(self):
        set_flag('platform_calm_v1', enabled=True, reason='DESIGN-02 receipt queue')
        first = self.client.get(self.url)
        self.assertTemplateUsed(first, 'frontend_v1/calm/backoffice/receipts.html')
        self.assertContains(first, 'data-calm-page="admin-receipts"')
        self.assertEqual(first.context['queue_receipt'].pk, self.receipts[0].pk)
        self.assertContains(first, '1 / 3')
        self.assertContains(first, '<h1>Birinchi</h1>', html=True)
        self.assertNotContains(first, '<h1>Ikkinchi</h1>', html=True)
        for field in ('name="receipt_id"', 'name="change_reason"', 'name="confirm_change"',
                      'value="verify"', 'value="reject"', 'csrfmiddlewaretoken'):
            self.assertContains(first, field)
        self.assertEqual(first.context['queue_previous_url'], '')
        second = self.client.get(self.url + first.context['queue_next_url'])
        self.assertEqual(second.context['queue_receipt'].pk, self.receipts[1].pk)
        self.assertContains(second, '2 / 3')
        for invalid in ('0', '9', '-1', 'x', '２'):
            with self.subTest(n=invalid):
                self.assertEqual(self.client.get(self.url, {'n': invalid}).context['queue_position'], 1)

    def test_decision_from_the_queue_uses_the_same_writer_and_moves_on(self):
        set_flag('platform_calm_v1', enabled=True, reason='DESIGN-02 receipt queue')
        response = self.client.post(self.url + '?n=2', {
            'receipt_id': self.receipts[1].pk, 'action': 'verify',
            'change_reason': 'Synthetic queue decision', 'confirm_change': 'on',
        })
        self.assertRedirects(response, self.url)
        self.receipts[1].refresh_from_db()
        self.assertTrue(self.receipts[1].is_verified)
        after = self.client.get(self.url)
        self.assertEqual(after.context['queue_total'], 2)
        self.assertContains(after, 'So‘nggi qarorlar')
        missing = self.client.post(self.url, {'receipt_id': self.receipts[0].pk, 'action': 'verify'})
        self.assertRedirects(missing, self.url)
        self.receipts[0].refresh_from_db()
        self.assertFalse(self.receipts[0].is_verified)

    def test_capability_gate_and_empty_state_are_unchanged(self):
        set_flag('platform_calm_v1', enabled=True, reason='DESIGN-02 receipt queue')
        self.client.force_login(self.teacher)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.force_login(self.owner)
        PaymentReceipt.objects.all().delete()
        empty = self.client.get(self.url)
        self.assertIsNone(empty.context['queue_receipt'])
        self.assertContains(empty, 'Tasdiq kutayotgan chek yo‘q')
