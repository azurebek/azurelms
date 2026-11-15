"""DESIGN-02: eskiz tuzilishidagi boshqaruv sahifalari — tarif kartalari va o'quvchi kartasi."""
from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from cohorts.models import Cohort, Enrollment
from core.flags import set_flag
from courses.models import Course, Lesson, Module
from subscriptions.models import Plan, PlanFeature


@override_settings(GEMINI_API_KEY='', TELEGRAM_BOT_TOKEN='')
class CalmAdminPagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.owner = User.objects.create_user('calm-owner', 'calm-owner@example.test', is_staff=True, is_superuser=True)
        cls.teacher = User.objects.create_user('calm-teacher', 'calm-teacher@example.test', is_staff=True)
        cls.learner = User.objects.create_user('calm-learner', 'calm-learner@example.test', first_name='Lola',
                                               phone_number='998907654321')
        cls.course = Course.objects.create(title='Calm kursi', instructor=cls.teacher)
        cls.lesson = Lesson.objects.create(module=Module.objects.create(course=cls.course, title='Modul'), title='Birinchi dars')
        cohort = Cohort.objects.create(course=cls.course, name='Calm guruhi', start_date=date(2026, 10, 1))
        Enrollment.objects.create(student=cls.learner, cohort=cohort, status='active')
        cls.plan = Plan.objects.create(name='Standart', price=259000, description='<p>Guruhda <b>8</b> kishigacha</p>',
                                       order=1, is_popular=True, cohort_capacity_limit=8)
        PlanFeature.objects.create(plan=cls.plan, name='Jonli darslar', is_included=True, order=1)
        PlanFeature.objects.create(plan=cls.plan, name='Yozma tekshiruv', is_included=False, order=2)
        Plan.objects.create(name='Eski tarif', price=149000, description='', order=2, is_available_for_purchase=False)

    def setUp(self):
        set_flag('backoffice_unified_navigation', enabled=True, reason='DESIGN-02 admin pages')
        set_flag('backoffice_student_support', enabled=True, reason='DESIGN-02 admin pages')

    def calm(self):
        set_flag('platform_calm_v1', enabled=True, reason='DESIGN-02 admin pages')

    def test_plans_flag_off_keeps_the_old_template_and_owner_gate(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse('backoffice_workspace_plans'))
        self.assertTemplateNotUsed(response, 'frontend_v1/calm/backoffice/workspace/plans.html')
        self.assertNotContains(response, 'data-calm-page="admin-plans"')
        self.calm()
        self.client.force_login(self.teacher)
        self.assertEqual(self.client.get(reverse('backoffice_workspace_plans')).status_code, 403)

    def test_plan_cards_show_stored_price_chips_features_and_safe_description(self):
        self.calm()
        self.client.force_login(self.owner)
        response = self.client.get(reverse('backoffice_workspace_plans'))
        self.assertTemplateUsed(response, 'frontend_v1/calm/backoffice/workspace/plans.html')
        self.assertContains(response, 'data-calm-page="admin-plans"')
        self.assertContains(response, 'Guruhda 8 kishigacha')
        self.assertNotContains(response, '<b>8</b>')
        for text in ('Ommabop', 'Sotuvda', 'Sotuv yopiq', 'Guruh: 8 kishigacha', 'Jonli darslar', 'Yozma tekshiruv',
                     'Guruh sig‘imi bilan cheklanmagan', reverse('backoffice_plan_edit', args=[self.plan.pk])):
            self.assertContains(response, text)
        self.assertContains(response, 'class="is-excluded"', count=1)

    def test_student_card_follows_the_sketch_and_keeps_contact_scope(self):
        url = reverse('backoffice_workspace_student', kwargs={'student_id': self.learner.pk})
        params = {'course': self.course.pk, 'lesson': self.lesson.pk}
        self.client.force_login(self.teacher)
        self.assertTemplateNotUsed(self.client.get(url, params), 'frontend_v1/calm/backoffice/workspace/student.html')
        self.calm()
        page = self.client.get(url, params)
        self.assertTemplateUsed(page, 'frontend_v1/calm/backoffice/workspace/student.html')
        self.assertContains(page, 'data-calm-page="admin-student"')
        self.assertContains(page, '<h1>Lola</h1>', html=True)
        for text in ('d2-admin-tabs', 'Qaysi darsga kira olmayapti?', 'd2-diagnosis--open', 'Qayta tekshirish',
                     'A’zolik', 'Calm guruhi', 'name="course"', 'name="lesson"'):
            self.assertContains(page, text)
        # Telefon faqat platforma egasiga; ustoz uchun bildirishnomalar tabi yo'q.
        self.assertNotContains(page, '998907654321')
        self.assertNotContains(page, 'topic=delivery')
        self.client.force_login(self.owner)
        owner_page = self.client.get(url, params)
        self.assertContains(owner_page, '998907654321')
        self.assertContains(owner_page, 'topic=delivery')
        results = self.client.get(url, {**params, 'topic': 'results'})
        self.assertEqual(results.status_code, 200)
        self.assertContains(results, 'student-evidence.css')

    def test_groups_cards_keep_scope_and_owner_only_actions(self):
        url = reverse('backoffice_workspace_groups')
        self.client.force_login(self.teacher)
        self.assertTemplateNotUsed(self.client.get(url), 'frontend_v1/calm/backoffice/workspace/groups.html')
        self.calm()
        page = self.client.get(url)
        self.assertTemplateUsed(page, 'frontend_v1/calm/backoffice/workspace/groups.html')
        for text in ('data-calm-page="admin-groups"', 'Calm guruhi', 'Calm kursi', 'Darslar ruxsati', 'Davomat', 'name="status"'):
            self.assertContains(page, text)
        for owner_only in ('Yangi guruh', 'Guruh sozlamalari', 'A’zolar'):
            self.assertNotContains(page, owner_only)
        self.assertContains(self.client.get(url, {'q': 'yoq-guruh'}), 'Guruh topilmadi')
        self.client.force_login(self.owner)
        owner_page = self.client.get(url)
        for owner_only in ('Yangi guruh', 'Guruh sozlamalari', 'A’zolar'):
            self.assertContains(owner_page, owner_only)
