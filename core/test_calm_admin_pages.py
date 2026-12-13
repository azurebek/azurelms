"""DESIGN-02: eskiz tuzilishidagi boshqaruv sahifalari — tarif kartalari va o'quvchi kartasi."""
from collections import Counter
from datetime import date

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from blog.models import BlogPost
from cohorts.models import Cohort, Enrollment
from core.flags import set_flag
from courses.models import Course, Exam, Lesson, Module
from frontend.a11y_probe import page_forms, probe
from sit.models import University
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

    def test_remaining_sketch_pages_choose_calm_only_when_enabled(self):
        self.client.force_login(self.owner)
        for slug in ('backoffice_course_workspace', 'backoffice_practice_authoring', 'backoffice_design_workspace',
                     'frontend_v1_library', 'frontend_v1_editors'):
            set_flag(slug, enabled=True, reason='DESIGN-02 remaining admin pages')
        cohort = Cohort.objects.get(course=self.course)
        exam = Exam.objects.create(course=self.course, title='Nazorat', exam_type='midterm', weight_percentage=100)
        post = BlogPost.objects.create(author=self.owner, title='Namuna maqola')
        university = University.objects.create(name='Namuna universitet', short_name='NU', city='Istanbul')
        cases = (
            ('backoffice_ai_control', (), 'admin-ai'),
            ('backoffice_brand', (), 'admin-brand'),
            ('backoffice_lesson_edit', (self.lesson.pk,), 'admin-lesson'),
            ('backoffice_design', (), 'admin-design'),
            ('backoffice_control', (), 'admin-status'),
            ('backoffice_release_readiness', (), 'admin-release-readiness'),
            ('backoffice_exam_edit', (exam.pk,), 'admin-exam'),
            ('blog:studio', (), 'admin-blog'),
            ('blog:studio_edit', (post.slug,), 'admin-blog-editor'),
            ('backoffice_legal_documents', (), 'admin-legal-content'),
            ('backoffice_workspace_course', (self.course.pk,), 'admin-course'),
            ('library_backoffice:resources', (), 'admin-materials'),
            ('library_backoffice:resource_create', (), 'admin-material-editor'),
            ('backoffice_workspace_search', (), 'admin-search'),
            ('backoffice_landing', (), 'admin-site-home'),
            ('sit_backoffice:dashboard', (), 'admin-sit'),
            ('sit_backoffice:university_edit', (university.pk,), 'admin-university-editor'),
            ('backoffice_workspace_settings', (), 'admin-backoffice_workspace_settings'),
            ('backoffice_workspace_quiz_new', (self.course.pk, self.lesson.pk), 'admin-quiz'),
            ('backoffice_workspace_assignment_new', (self.course.pk, self.lesson.pk), 'admin-assignment'),
            ('backoffice_users', (), 'admin-staff'),
            ('backoffice_cohort_members', (cohort.pk,), 'admin-group-members'),
            ('backoffice_cohort_edit', (cohort.pk,), 'admin-group-settings'),
        )
        logout_url = reverse('logout')
        legacy_contracts = {}
        for enabled in (False, True):
            set_flag('platform_calm_v1', enabled=enabled, reason='DESIGN-02 renderer boundary')
            for name, args, marker in cases:
                with self.subTest(name=name, calm=enabled):
                    params = {'role': 'teachers'} if name == 'backoffice_users' else {}
                    with CaptureQueriesContext(connection) as queries:
                        response = self.client.get(reverse(name, args=args), params)
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(f'data-calm-page="{marker}"'.encode() in response.content, enabled)
                    html = response.content.decode()
                    post_forms = Counter(
                        (form['action'], tuple(sorted(form['controls'])))
                        for form in page_forms(html) if form['method'] == 'post' and form['action'] != logout_url
                    )
                    if enabled:
                        legacy_queries, legacy_forms = legacy_contracts[name]
                        self.assertLessEqual(len(queries), legacy_queries)
                        self.assertEqual(post_forms, legacy_forms)
                        if name == 'backoffice_workspace_course':
                            self.assertContains(response, 'data-active-pane="outline"')
                        self.assertEqual(
                            [finding for finding in probe(html) if finding.rule in {
                                'aria-valid-ref', 'label', 'label-for-missing', 'duplicate-id', 'duplicate-id-active',
                            }],
                            [],
                        )
                    else:
                        legacy_contracts[name] = (len(queries), post_forms)
