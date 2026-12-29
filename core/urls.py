from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.conf import settings
from django.conf.urls.static import static

from frontend.views import home_view, home_lead_view, about_view, legal_page_view
from courses.views import certificate_verify
from frontend.crawler_views import robots_txt, sitemap_xml
from core import health_views
from core import views as core_views
from core import teacher_views
from core import backoffice_workspace as workspace
from core import backoffice_practice as practice
from core import backoffice_sections as sections
from core import backoffice_search as search
from core import student_support_views as student_support
from core import design_views
from core import backoffice_claims
from core import backoffice_legal
from core import backoffice_leads, backoffice_release, backoffice_site_settings, home_editor, landing_editor, landing_media
from subscriptions import backoffice_views as catalog_views

handler404 = "core.views.page_not_found"
handler403 = "core.views.permission_denied"
handler500 = "core.views.server_error"

urlpatterns = [
    # Bosh sahifa (Home / Landing)
    path('', home_view, name='home'),
    path('ariza/', home_lead_view, name='home_lead'),
    path('about/', about_view, name='about'),
    path('privacy-policy/', legal_page_view, {"page_type": "privacy"}, name='privacy_policy'),
    path('terms-of-service/', legal_page_view, {"page_type": "terms"}, name='terms_of_service'),
    # Sertifikatni tasodifiy kod bilan ochiq tekshirish (PUB1.5c; owner flagi bilan).
    path('certificates/verify/<str:token>/', certificate_verify, name='certificate_verify'),
    path('faq/', legal_page_view, {"page_type": "faq"}, name='faq_page'),
    # Crawler uchun: sitemap ko'rsatkichi va faqat e'lon qilingan canonical URL'lar (PUB1.1c).
    path('robots.txt', robots_txt, name='robots_txt'),
    path('sitemap.xml', sitemap_xml, name='sitemap_xml'),
    
    # Users (Auth)
    path('users/', include('users.urls')),

    # Courses
    path('courses/', include('courses.urls')),

    # Darsga biriktirilgan materialning fayli (o'quvchi uchun yagona manzil).
    path('library/', include(('library.urls', 'library'), namespace='library')),
    
    # Pricing/Subscriptions
    path('pricing/', include('subscriptions.urls', namespace='subscriptions')),

    # Public blog
    path('blog/', include(('blog.urls', 'blog'), namespace='blog')),

    # Study in Turkey portal
    path('sit/', include(('sit.urls', 'sit'), namespace='sit')),
    
    # Cohorts / Checkout
    path('checkout/', include('cohorts.urls', namespace='cohorts')),
    
    # Messenger / Chat
    path('messenger/', include('messenger.urls', namespace='messenger')),
    path('classbook/', include('classbook.urls', namespace='classbook')),
    
    # Bot Webhooks
    path('bot/', include('bot.urls')),
    
    # CKEditor rasm yuklash manzili
    path("ckeditor5/", include('django_ckeditor_5.urls'), name="ck_editor_5_upload_file"),

    # Liveness/readiness — auth talab qilmaydi, orkestrator uchun (A1a).
    path('healthz', health_views.healthz, name='healthz'),
    path('readyz', health_views.readyz, name='readyz'),

    # Holat sahifalari (texnik ishlar va offline)
    path('maintenance/', core_views.maintenance, name='maintenance'),
    path('offline/', core_views.offline, name='offline'),
    path('backoffice/sit/', include(('sit.backoffice_urls', 'sit_backoffice'), namespace='sit_backoffice')),
    path('backoffice/control/ai-kill-switch/', core_views.backoffice_ai_kill_switch, name='backoffice_ai_kill_switch'),
    path('backoffice/control/ai-circuit-reset/', core_views.backoffice_ai_circuit_reset, name='backoffice_ai_circuit_reset'),
    path('backoffice/control/flags/', core_views.backoffice_feature_flags, name='backoffice_feature_flags'),
    path('backoffice/control/runtime-settings/', core_views.backoffice_runtime_settings, name='backoffice_runtime_settings'),
    path('backoffice/control/ai-cost/', core_views.backoffice_ai_cost, name='backoffice_ai_cost'),
    path('backoffice/control/dead-letter/', core_views.backoffice_dead_letter, name='backoffice_dead_letter'),
    path('backoffice/control/brand/', core_views.backoffice_brand, name='backoffice_brand'),
    path('backoffice/control/design/', design_views.studio, name='backoffice_design'),
    path('backoffice/control/design/state/', design_views.state, name='backoffice_design_state'),
    path('backoffice/control/design/command/', design_views.command, name='backoffice_design_command'),
    path('design/theme.css', design_views.theme_css, name='design_theme_css'),
    path('backoffice/landing/media/', landing_media.landing_media, name='backoffice_landing_media'),
    path('backoffice/landing/blocks/', home_editor.studio, name='backoffice_home'),
    path('backoffice/landing/blocks/command/', home_editor.command, name='backoffice_home_command'),
    path('backoffice/landing/blocks/image/', home_editor.image, name='backoffice_home_image'),
    path('backoffice/landing/blocks/preview/', home_editor.preview, name='backoffice_home_preview'),
    path('backoffice/landing/', landing_editor.landing, name='backoffice_landing'),
    path('backoffice/claims/', backoffice_claims.claim_evidence, name='backoffice_claim_evidence'),
    # Huquqiy hujjat versiyalari (PUB1.5a).
    path('backoffice/legal/', backoffice_legal.legal_documents, name='backoffice_legal_documents'),
    path('backoffice/legal/new/<str:kind>/', backoffice_legal.legal_edit, name='backoffice_legal_new'),
    path('backoffice/legal/<int:pk>/edit/', backoffice_legal.legal_edit, name='backoffice_legal_edit'),
    path('backoffice/legal/<int:pk>/preview/', backoffice_legal.legal_preview, name='backoffice_legal_preview'),
    # Ochiq sayt reliz tayyorligi va owner tasdig'i (PUB1.8b).
    path('backoffice/site-settings/', backoffice_site_settings.site_settings, name='backoffice_site_settings'),
    path('backoffice/release/', backoffice_release.release_readiness_view, name='backoffice_release_readiness'),
    path('backoffice/receipts/', core_views.backoffice_receipts, name='backoffice_receipts'),
    path('backoffice/catalog/', catalog_views.catalog, name='backoffice_catalog'),
    path('backoffice/catalog/plans/<int:plan_id>/', catalog_views.plan_editor, name='backoffice_plan_edit'),
    path('backoffice/catalog/cohorts/new/', catalog_views.cohort_editor, name='backoffice_cohort_create'),
    path('backoffice/catalog/cohorts/<int:cohort_id>/', catalog_views.cohort_editor, name='backoffice_cohort_edit'),
    path('backoffice/catalog/cohorts/<int:cohort_id>/members/', catalog_views.cohort_members, name='backoffice_cohort_members'),
    path('backoffice/control/', core_views.backoffice_control, name='backoffice_control'),
    path('backoffice/', core_views.backoffice_dashboard, name='backoffice_dashboard'),
    path('backoffice/workspace/', workspace.home, name='backoffice_workspace_home'),
    path('backoffice/workspace/search/', search.search, name='backoffice_workspace_search'),
    path('backoffice/workspace/payments/', sections.payments, name='backoffice_workspace_payments'),
    path('backoffice/workspace/payments/plans/', sections.plans, name='backoffice_workspace_plans'),
    path('backoffice/workspace/site/', sections.site, name='backoffice_workspace_site'),
    path('backoffice/workspace/settings/', sections.settings, name='backoffice_workspace_settings'),
    path('backoffice/workspace/groups/', sections.groups, name='backoffice_workspace_groups'),
    path('backoffice/workspace/students/', student_support.students, name='backoffice_workspace_students'),
    path('backoffice/workspace/students/<int:student_id>/', student_support.student, name='backoffice_workspace_student'),
    path('backoffice/workspace/courses/', workspace.courses, name='backoffice_workspace_courses'),
    path('backoffice/workspace/courses/new/', workspace.course_editor, name='backoffice_workspace_course_create'),
    path('backoffice/workspace/courses/<int:course_id>/settings/', workspace.course_editor, name='backoffice_workspace_course_edit'),
    path('backoffice/workspace/courses/<int:course_id>/', workspace.course, name='backoffice_workspace_course'),
    path('backoffice/workspace/courses/<int:course_id>/lessons/<int:lesson_id>/assignments/new/', practice.assignment_editor, name='backoffice_workspace_assignment_new'),
    path('backoffice/workspace/courses/<int:course_id>/lessons/<int:lesson_id>/assignments/<int:assignment_id>/', practice.assignment_editor, name='backoffice_workspace_assignment_edit'),
    path('backoffice/workspace/courses/<int:course_id>/lessons/<int:lesson_id>/quizzes/new/', practice.quiz_editor, name='backoffice_workspace_quiz_new'),
    path('backoffice/workspace/courses/<int:course_id>/lessons/<int:lesson_id>/quizzes/<int:quiz_id>/', practice.quiz_editor, name='backoffice_workspace_quiz_edit'),
    path('backoffice/users/', core_views.backoffice_users, name='backoffice_users'),
    path('backoffice/leads/', backoffice_leads.leads, name='backoffice_leads'),
    path('backoffice/chats/', core_views.backoffice_chats, name='backoffice_chats'),
    path('backoffice/courses/', core_views.backoffice_courses, name='backoffice_courses'),
    path('backoffice/courses/new/', core_views.backoffice_course_editor, name='backoffice_course_create'),
    path('backoffice/courses/<int:course_id>/', core_views.backoffice_course_editor, name='backoffice_course_edit'),
    path('backoffice/lessons/', core_views.backoffice_lesson_editor, name='backoffice_lessons'),
    path('backoffice/lessons/<int:lesson_id>/', core_views.backoffice_lesson_editor, name='backoffice_lesson_edit'),
    path('backoffice/exams/', core_views.backoffice_exam_editor, name='backoffice_exams'),
    path('backoffice/exams/<int:exam_id>/', core_views.backoffice_exam_editor, name='backoffice_exam_edit'),
    path('backoffice/ai-control/', core_views.backoffice_ai_control, name='backoffice_ai_control'),

    # Material kutubxonasi - ichki kontent ombori (faqat staff).
    path(
        'backoffice/library/',
        include(('library.backoffice_urls', 'library_backoffice'), namespace='library_backoffice'),
    ),

    # TeacherShell — o'qituvchi paneli
    path('teacher/', teacher_views.teacher_dashboard, name='teacher_dashboard'),
    path('teacher/cohorts/', teacher_views.teacher_cohorts, name='teacher_cohorts'),
    path('teacher/students/', teacher_views.teacher_students, name='teacher_students'),
    path('teacher/courses/', teacher_views.teacher_courses_view, name='teacher_courses'),
    path('teacher/grading/', teacher_views.teacher_grading, name='teacher_grading'),
    path('teacher/grading/exam/<int:attempt_id>/', teacher_views.teacher_grade_exam, name='teacher_grade_exam'),
    path('teacher/grading/assignment/<int:submission_id>/', teacher_views.teacher_grade_assignment, name='teacher_grade_assignment'),
    path('teacher/attendance/', teacher_views.teacher_attendance, name='teacher_attendance'),
    path('teacher/release/', teacher_views.teacher_release, name='teacher_release'),
]

if settings.PROMETHEUS_ENABLED:
    urlpatterns.insert(0, path('', include('django_prometheus.urls')))

if settings.ENABLE_LEGACY_ADMIN:
    urlpatterns.insert(0, path('admin/', admin.site.urls))

# Rivojlanish (Development) vaqtida rasmlarni brauzerda ko'rish uchun:
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
