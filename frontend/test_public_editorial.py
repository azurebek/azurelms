"""PUBLIC-02 / PE2 — editorial ramka: renderer tanlovi, flag matritsasi va bitta ramka.

Flag OFF'da hech narsa o'zgarmaydi; ON bo'lsa barcha V1 ochiq sahifalar yangi header/footer ichida, mazmuni
hozirgi V1 shablonidan (sahifama-sahifa ko'chish). Ikkala flag bitta so'rovda o'qiladi — so'rov byudjeti
qulflangan ochiq sahifalarga yangi so'rov qo'shilmaydi.
"""
from unittest.mock import patch
from urllib.parse import quote

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import DatabaseError, connection
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from aicontrol.models import FeatureFlag
from core.flags import flags_enabled
from frontend.a11y_probe import missing_fragment_targets, probe
from frontend.models import LegalPage, SiteSettings
from frontend.public_content import CALM, EDITORIAL, LEGACY, V1, current_renderer
from frontend.public_v1 import public_template_names
# Modul orqali — klass bu modul nomlar fazosiga tushsa, uning testlari bu yerda ham ikkinchi marta yuguradi.
from frontend import test_public_v1 as v1_world

EDITORIAL_BASE = "frontend_v1/editorial/base.html"
CALM_PUBLIC_BASE = "frontend_v1/calm/public/base.html"
CALM_LANDING = "frontend_v1/calm/index.html"
# Editorial nusxasi bor sahifalar (PE3+ har kesimda to'ldiradi); qolganlari hozirgi V1 shablonida.
PORTED = {
    "index.html",
    "about.html",
    "courses/course_list.html",
    "courses/course_detail.html",
    "subscriptions/pricing.html",
    "blog/post_list.html",
    "blog/post_detail.html",
    "sit/home.html",
    "sit/university_list.html",
    "sit/university_detail.html",
    "sit/knowledge_detail.html",
    "legal_page.html",
}
PNG = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89"
       b"\x00\x00\x00\rIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82")


def real_png():
    """Pillow'dan o'tadigan haqiqiy PNG (kurs rasmi saqlashda qayta ishlanadi)."""
    from io import BytesIO

    from PIL import Image

    buffer = BytesIO()
    Image.new("RGB", (8, 8), (18, 87, 230)).save(buffer, "PNG")
    return buffer.getvalue()


def set_flags(*, v1, editorial, calm=False):
    FeatureFlag.objects.update_or_create(slug="frontend_v1_public", defaults={"enabled": v1})
    FeatureFlag.objects.update_or_create(slug="public_editorial_v1", defaults={"enabled": editorial})
    FeatureFlag.objects.update_or_create(slug="platform_calm_v1", defaults={"enabled": calm})


class RendererChoiceTests(TestCase):
    def test_flags_enabled_reads_overrides_and_defaults_in_one_query(self):
        FeatureFlag.objects.create(slug="frontend_v1_public", enabled=True)
        with self.assertNumQueries(1):
            flags = flags_enabled("frontend_v1_public", "public_editorial_v1")
        self.assertEqual(flags, {"frontend_v1_public": True, "public_editorial_v1": False})
        with patch("aicontrol.models.FeatureFlag.objects.filter", side_effect=DatabaseError("yo'q")):
            self.assertEqual(flags_enabled("public_editorial_v1"), {"public_editorial_v1": False})

    def test_editorial_needs_v1_and_the_decision_is_one_query(self):
        for v1, editorial, expected in ((False, False, LEGACY), (False, True, LEGACY), (True, False, V1), (True, True, EDITORIAL)):
            set_flags(v1=v1, editorial=editorial)
            with self.subTest(v1=v1, editorial=editorial), self.assertNumQueries(1):
                self.assertEqual(current_renderer(), expected)

        set_flags(v1=True, editorial=False, calm=True)
        with self.assertNumQueries(1):
            self.assertEqual(current_renderer(), CALM)
        set_flags(v1=False, editorial=True, calm=True)
        with self.assertNumQueries(1):
            self.assertEqual(current_renderer(), LEGACY)

    def test_template_names_fall_back_to_the_current_v1_page(self):
        self.assertEqual(public_template_names("index.html", V1), ["frontend_v1/public/index.html"])
        self.assertEqual(public_template_names("index.html", EDITORIAL),
                         ["frontend_v1/editorial/index.html", "frontend_v1/public/index.html"])
        self.assertEqual(public_template_names("index.html", CALM), [
            "frontend_v1/calm/index.html", "frontend_v1/editorial/index.html", "frontend_v1/public/index.html",
        ])

    def test_calm_flag_selects_the_dedicated_landing_in_the_quiet_public_frame(self):
        set_flags(v1=True, editorial=False, calm=True)
        response = self.client.get(reverse("home"))
        self.assertTemplateUsed(response, CALM_LANDING)
        self.assertTemplateNotUsed(response, "frontend_v1/editorial/index.html")
        self.assertTemplateUsed(response, CALM_PUBLIC_BASE)
        self.assertContains(response, 'class="s-calm s-editorial d2-public"')
        self.assertContains(response, 'class="d2-public-body d2-landing-body"')
        self.assertContains(response, "/static/frontend_v1/css/calm.css")
        self.assertContains(response, "/static/frontend_v1/css/calm-public.css")
        self.assertNotContains(response, "/static/frontend_v1/css/public-editorial.css")

    def test_calm_default_off_and_explicit_off_have_identical_public_bytes(self):
        set_flags(v1=True, editorial=True, calm=False)
        explicit_off = self.client.get(reverse("home"))
        FeatureFlag.objects.filter(slug="platform_calm_v1").delete()
        default_off = self.client.get(reverse("home"))
        self.assertEqual(default_off.content, explicit_off.content)
        self.assertNotContains(default_off, "frontend_v1/css/calm.css")


class EditorialFrameTests(TestCase):
    """14 ta V1 ochiq marshrut (`PublicV1Tests` dunyosi) uchala holatda."""

    setUp = v1_world.PublicV1Tests.setUp
    routes = v1_world.PublicV1Tests.routes

    def publish_legal(self):
        for kind in ("privacy", "terms", "faq"):
            LegalPage.objects.create(page_type=kind, title=f"Owner {kind}", content="<p>Owner matni</p>")
        from frontend.testing_legal import publish_all_legal

        publish_all_legal()

    def test_every_v1_route_gets_the_editorial_frame_only_when_both_flags_are_on(self):
        self.publish_legal()
        for v1, editorial in ((True, True), (True, False), (False, True)):
            set_flags(v1=v1, editorial=editorial)
            for name, args, template in self.routes():
                with self.subTest(name=name, v1=v1, editorial=editorial):
                    response = self.client.get(reverse(name, args=args))
                    self.assertEqual(response.status_code, 200)
                    html = response.content.decode()
                    on = v1 and editorial
                    if v1:
                        # Ko'chirilgan sahifa editorial nusxadan, qolgani hozirgi V1 shablonidan.
                        ported = on and template in PORTED
                        self.assertTemplateUsed(response, ("frontend_v1/editorial/" if ported else "frontend_v1/public/") + template)
                        self.assertIn("private", response["Cache-Control"])
                    self.assertEqual(EDITORIAL_BASE in [t.name for t in response.templates], on)
                    self.assertEqual('class="s-editorial"' in html, on)
                    self.assertEqual("frontend_v1/css/public-editorial.css" in html, on)
                    self.assertEqual("data-editorial-footer" in html, on)
                    if on:
                        # Footer to'q (inverse) bandda; menyu va footer guruhlari bitta manbadan.
                        band = html[html.index("data-editorial-footer"):]
                        self.assertIn('data-surface="inverse"', html[html.index("p-public-band"):html.index("data-editorial-footer")])
                        self.assertIn('class="s-public-footer"', band)
                        self.assertEqual(html.count('aria-label="Asosiy navigatsiya"'), 1)
                        self.assertNotIn("frontend_v1/css/auth.css", html)

    def test_every_public_route_keeps_its_editorial_contract_inside_the_calm_frame(self):
        self.publish_legal()
        set_flags(v1=True, editorial=False, calm=True)
        dedicated_pages = {
            "home", "about", "courses", "course_detail", "blog:list", "blog:detail",
            "sit:home", "sit:university_list", "sit:university_detail",
            "privacy_policy", "terms_of_service", "faq_page",
        }
        for name, args, template in self.routes():
            with self.subTest(name=name):
                response = self.client.get(reverse(name, args=args))
                self.assertEqual(response.status_code, 200)
                prefix = "frontend_v1/calm/" if name in dedicated_pages else "frontend_v1/editorial/"
                self.assertTemplateUsed(response, prefix + template)
                if name in dedicated_pages:
                    self.assertContains(response, 'data-calm-page="')
                self.assertTemplateUsed(response, CALM_PUBLIC_BASE)
                self.assertContains(response, 'class="s-calm s-editorial d2-public"')
                self.assertContains(response, "/static/frontend_v1/css/calm-public.css")
                self.assertNotContains(response, "/static/frontend_v1/css/public-editorial.css")
                self.assertContains(response, "data-editorial-footer")

    def test_the_frame_adds_no_query(self):
        # Faqat hali ko'chirilmagan sahifalar: ramkaning o'zi so'rov qo'shmaydi (bandlar o'z testida).
        counts = {}
        for editorial in (False, True):
            set_flags(v1=True, editorial=editorial)
            for name in ("blog:list", "sit:home"):
                with CaptureQueriesContext(connection) as queries:
                    self.assertEqual(self.client.get(reverse(name)).status_code, 200)
                counts[(name, editorial)] = len(queries)
        for name in ("blog:list", "sit:home"):
            self.assertEqual(counts[(name, True)], counts[(name, False)], name)


@override_settings(MEDIA_ROOT="")
class EditorialLogoTests(TestCase):
    def setUp(self):
        set_flags(v1=True, editorial=True)

    def test_without_an_uploaded_wordmark_the_mark_and_name_remain(self):
        html = self.client.get(reverse("home")).content.decode()
        header = html[html.index('<header class="s-public-header"'):html.index("</header>")]
        self.assertIn("s-brand__mark", header)
        self.assertIn(SiteSettings.load().brand_name, header)
        self.assertNotIn("s-public-logo", header)

    def test_uploaded_wordmarks_follow_the_theme_in_header_and_footer(self):
        with self.settings(MEDIA_ROOT=self.tmp_media()):
            settings_row = SiteSettings.load()
            settings_row.logo_image = SimpleUploadedFile("yorug.png", PNG, content_type="image/png")
            settings_row.logo_dark_image = SimpleUploadedFile("tuq.png", PNG, content_type="image/png")
            settings_row.save()
            html = self.client.get(reverse("home")).content.decode()
        header = html[html.index('<header class="s-public-header"'):html.index("</header>")]
        self.assertEqual(header.count("s-public-logo"), 2)
        self.assertIn('class="s-theme-light"', header)
        self.assertIn('class="s-theme-dark"', header)
        footer = html[html.index("data-editorial-footer"):]
        self.assertIn("s-public-logo", footer)
        self.assertIn(settings_row.logo_dark_image.url, footer)

    def tmp_media(self):
        import tempfile

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        return directory.name


class EditorialHomeAboutTests(TestCase):
    """PE3: editorial bosh sahifa va "Biz haqimizda" — owner mazmuni, rostlik qoidalari, bo'sh holat, so'rov soni."""

    def setUp(self):
        set_flags(v1=True, editorial=True)

    def journal_and_sit(self, count):
        from django.utils import timezone

        from blog.models import BlogPost, BlogTag
        from sit.models import University, UniversityFaculty, UniversityProgram

        User = get_user_model()
        author = User.objects.filter(username="jurnal-muallif").first() or User.objects.create_user(
            "jurnal-muallif", email="muallif@example.test")
        tag, _ = BlogTag.objects.get_or_create(slug="grammatika", defaults={"name": "Grammatika"})
        offset = BlogPost.objects.count()
        for index in range(offset, offset + count):
            post = BlogPost.objects.create(title=f"Maqola {index}", author=author, excerpt=f"Qisqa {index}",
                                           body="<p>Matn</p>", status=BlogPost.STATUS_PUBLISHED,
                                           published_at=timezone.now())
            post.tags.add(tag)
            # Eng og'ir holat: faqat bittasi "bosh sahifada" belgilangan — qolgani zaxira so'rovidan keladi;
            # har birida fakultet va dastur (prefetch) bor.
            university = University.objects.create(
                name=f"Universitet {index}", short_name=f"U{index}", city="Istanbul", is_published=True,
                admission_status="open", is_featured=index == 0, source_url="https://example.edu.tr/",
                last_verified_on=timezone.now().date())
            faculty = UniversityFaculty.objects.create(university=university, name="Muhandislik")
            UniversityProgram.objects.create(faculty=faculty, name="Dasturlash", degree_level="bachelor",
                                             language="tr", duration="4 yil", tuition_fee=1200)

    def count(self, url):
        self.client.get(url)
        with CaptureQueriesContext(connection) as queries:
            response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        return response, len(queries)

    def test_home_bands_have_a_flat_query_count(self):
        from frontend.test_public_content import EDITORIAL_HOME_BUDGET

        counts = []
        for size in (6, 6):
            self.journal_and_sit(size)
            response, total = self.count(reverse("home"))
            self.assertTemplateUsed(response, "frontend_v1/editorial/index.html")
            counts.append(total)
        self.assertEqual(counts[0], counts[1], "maqola/universitet soniga qarab so'rov ko'paymasin")
        self.assertLessEqual(counts[1], EDITORIAL_HOME_BUDGET, counts)

    def test_calm_landing_uses_real_content_and_keeps_editorial_query_count(self):
        from courses.models import Course
        from frontend.models import LandingPage, Statistic
        from frontend.test_public_claims import approve_for_test

        page = LandingPage.load()
        page.hero_title_start = "Egasi yozgan sarlavha"
        page.hero_image = ""
        page.hero_video = ""
        page.save()
        SiteSettings.load()
        SiteSettings.objects.update(telegram_url="https://t.me/azurelms")
        course = Course.objects.create(title="Sinov kursi", level="beginner")
        Course.objects.create(title="Yashirin kurs", level="beginner", is_active=False)
        approve_for_test(Statistic.objects.create(value="31", label="Tasdiqlangan raqam"))
        Statistic.objects.create(value="999", label="Dalilsiz raqam")
        self.journal_and_sit(2)

        home = reverse("home")
        set_flags(v1=True, editorial=True, calm=False)
        baseline, baseline_queries = self.count(home)
        set_flags(v1=True, editorial=True, calm=True)
        response, calm_queries = self.count(home)
        self.assertEqual(calm_queries, baseline_queries)
        self.assertTemplateUsed(response, CALM_LANDING)
        self.assertTemplateNotUsed(baseline, CALM_LANDING)
        for content in (
            'data-calm-page="landing"', "Egasi yozgan sarlavha", 'class="p-public-card-grid d2-landing-steps"',
            "Sinov kursi", reverse("course_detail", args=[course.pk]), reverse("subscriptions:pricing"),
            'href="#kurslar"', 'id="kurslar"', 'name="level"', 'href="https://t.me/azurelms"',
            "Tasdiqlangan raqam", "Maqola 0", "Universitet 0",
        ):
            self.assertContains(response, content)
        for content in ("p-public-feature__media", "Yashirin kurs", "Dalilsiz raqam"):
            self.assertNotContains(response, content)
        html = response.content.decode()
        self.assertLess(html.index('id="hero-title"'), html.index('id="how-title"'))
        self.assertLess(html.index('id="how-title"'), html.index('id="courses-title"'))
        self.assertEqual(probe(html), [])
        self.assertEqual(missing_fragment_targets(html), [])

        SiteSettings.objects.update(telegram_url="javascript:invalid()")
        self.assertNotContains(self.client.get(home), "javascript:invalid()")
        SiteSettings.objects.update(telegram_url="https://t.me/azurelms")
        set_flags(v1=True, editorial=True, calm=False)
        self.assertEqual(self.client.get(home).content, baseline.content)

    def test_home_draws_owner_content_and_only_verified_or_consented_claims(self):
        from courses.models import Course
        from frontend.models import LandingPage, Statistic, Testimonial
        from frontend.test_public_claims import approve_for_test

        page = LandingPage.load()
        page.hero_title_start = "EGASI-SARLAVHA"
        page.final_cta_title = "EGASI-CHAQIRIQ"
        page.save()
        Course.objects.create(title="KURS-A1", description="<p>Tavsif</p>", level="beginner")
        approve_for_test(Statistic.objects.create(value="77", label="TASDIQLANGAN-RAQAM", order=0))
        Statistic.objects.create(value="999", label="DALILSIZ-RAQAM", order=1)
        Testimonial.objects.create(name="ROZILIKSIZ", text="ROZILIKSIZ-FIKR", order=0)
        self.journal_and_sit(2)
        response = self.client.get(reverse("home"))
        self.assertTemplateUsed(response, "frontend_v1/editorial/index.html")
        html = response.content.decode()
        for expected in ("EGASI-SARLAVHA", "EGASI-CHAQIRIQ", "KURS-A1", "TASDIQLANGAN-RAQAM", "Maqola 0", "Universitet 0",
                         'class="p-public-stats"', 'data-surface="inverse"'):
            self.assertIn(expected, html)
        for absent in ("DALILSIZ-RAQAM", "ROZILIKSIZ-FIKR", "p-public-picker--solo"):
            self.assertNotIn(absent, html)
        # Daraja tanlash — katalog filtrining o'zi qabul qiladigan qiymatlar.
        for value, label in Course.LEVEL_CHOICES:
            self.assertIn(f'<option value="{value}">', html)
        self.assertIn(f'action="{reverse("courses")}" method="get"', html)

    def test_empty_site_draws_no_fake_bands(self):
        html = self.client.get(reverse("home")).content.decode()
        self.assertIn("Hozircha kurslar e’lon qilinmagan", html)
        for absent in ('class="p-public-stats"', "Azure Journal</h2>", "Turkiyada o‘qish</h2>", "O‘quvchilar fikri"):
            self.assertNotIn(absent, html)
        # Raqamlar bandi bo'lmasa tanlash bandi chiqib turmaydi, oddiy oqimda.
        self.assertIn("p-public-picker--solo", html)

    def test_about_draws_owner_text_team_and_verified_numbers(self):
        from frontend.models import AboutPage, AboutStatistic, TeamMember
        from frontend.test_public_claims import approve_for_test

        page = AboutPage.load()
        page.mission_title = "EGASI-MAQSAD"
        page.save()
        TeamMember.objects.create(name="Dilnoza Karimova", role_1="Ustoz", role_2="", bio="<p>BIO-MATN</p>", order=0)
        approve_for_test(AboutStatistic.objects.create(value="12", label="TASDIQLANGAN-HAQIDA", order=0))
        AboutStatistic.objects.create(value="99", label="DALILSIZ-HAQIDA", order=1)
        response = self.client.get(reverse("about"))
        self.assertTemplateUsed(response, "frontend_v1/editorial/about.html")
        html = response.content.decode()
        for expected in ("EGASI-MAQSAD", "Dilnoza Karimova", "BIO-MATN", "TASDIQLANGAN-HAQIDA", "Qaysi kursdan boshlaysiz?"):
            self.assertIn(expected, html)
        self.assertNotIn("DALILSIZ-HAQIDA", html)

    def test_sit_home_and_platform_home_share_one_selection_rule(self):
        from sit.selectors import featured_open_universities

        self.journal_and_sit(5)
        expected = [university.pk for university in featured_open_universities(3)]
        self.assertEqual([u.pk for u in self.client.get(reverse("home")).context["sit_universities"]], expected)
        self.assertEqual([u.pk for u in self.client.get(reverse("sit:home")).context["featured_universities"]], expected)


class EditorialCatalogCoursePricingTests(TestCase):
    """PE4: katalog, kurs va tariflar — V1 bilan bitta tana, muqova so'rovsiz, tariflarda rostlik."""

    def setUp(self):
        from courses.models import Course, Lesson, Module

        set_flags(v1=True, editorial=True)
        self.courses = []
        for index in range(5):
            course = Course.objects.create(title=f"KURS-{index}", description=f"<p>Tavsif {index}</p>", level="beginner")
            module = Module.objects.create(course=course, title=f"Modul {index}")
            Lesson.objects.create(module=module, title=f"Dars {index}", content="<p>x</p>")
            self.courses.append(course)
        Course.objects.create(title="YOPIQ-KURS", description="<p>x</p>", level="beginner", is_active=False)

    def html(self, url):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        return response, response.content.decode()

    def test_calm_catalog_keeps_multiple_filters_and_normalized_return(self):
        path = reverse("courses") + "?q=KURS&level=beginner&level=intermediate&sort=oldest"
        with CaptureQueriesContext(connection) as previous:
            off = self.client.get(path)
        self.assertTemplateNotUsed(off, "frontend_v1/calm/courses/course_list.html")
        set_flags(v1=True, editorial=True, calm=True)
        with CaptureQueriesContext(connection) as current:
            response = self.client.get(path)
        self.assertEqual(len(current), len(previous))
        self.assertContains(response, 'data-calm-page="catalog"')
        self.assertContains(response, 'name="level" value="beginner" checked')
        self.assertContains(response, 'name="level" value="intermediate" checked')
        self.assertContains(response, 'value="oldest" selected')
        self.assertContains(response, f'?return_to={quote(path)}')
        self.assertNotContains(response, "YOPIQ-KURS")

    def test_calm_course_detail_uses_the_prefetched_program_and_offer(self):
        url = reverse("course_detail", args=[self.courses[0].pk])
        set_flags(v1=True, editorial=False)
        with CaptureQueriesContext(connection) as previous:
            off = self.client.get(url)
        self.assertTemplateNotUsed(off, "frontend_v1/calm/courses/course_detail.html")
        set_flags(v1=True, editorial=False, calm=True)
        with CaptureQueriesContext(connection) as current:
            response = self.client.get(url)
        self.assertEqual(len(current), len(previous))
        self.assertContains(response, 'data-calm-page="course-detail"')
        self.assertContains(response, 'href="#kurs-taklifi"')
        self.assertContains(response, 'id="kurs-taklifi"', count=1)
        self.assertContains(response, "Dars 0")
        self.assertContains(response, response.context["offer"].reason_label)

    def test_catalog_cards_get_a_cover_without_extra_queries(self):
        counts = {}
        for editorial in (False, True):
            set_flags(v1=True, editorial=editorial)
            self.client.get(reverse("courses"))
            with CaptureQueriesContext(connection) as queries:
                response, html = self.html(reverse("courses"))
            counts[editorial] = len(queries)
            self.assertTemplateUsed(response, "frontend_v1/public/courses/_catalog_body.html")
            self.assertEqual("p-public-cover" in html, editorial)
        self.assertEqual(counts[True], counts[False])

    def test_uploaded_course_image_becomes_the_cover(self):
        import tempfile

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        with self.settings(MEDIA_ROOT=directory.name):
            course = self.courses[0]
            course.cover_mode = "image"
            course.thumbnail = SimpleUploadedFile("muqova.png", real_png(), content_type="image/png")
            course.save()
            _, catalog = self.html(reverse("courses"))
            _, detail = self.html(reverse("course_detail", args=[course.pk]))
        for html in (catalog, detail):
            self.assertIn(course.thumbnail.url, html)
            self.assertIn("p-public-media__image", html)

    def test_course_page_next_step_is_the_same_markup_as_v1(self):
        import re

        course = self.courses[1]
        offers = {}
        for editorial in (False, True):
            set_flags(v1=True, editorial=editorial)
            response, html = self.html(reverse("course_detail", args=[course.pk]))
            self.assertTemplateUsed(response, "frontend_v1/public/courses/_detail_body.html")
            offers[editorial] = re.search(r'<section class="c-card p-public-detail__next".*?</section>', html, re.S).group(0)
        self.assertEqual(offers[True], offers[False])

    def test_related_courses_follow_the_catalog_rule_and_add_one_query(self):
        from courses.catalog import CatalogQuery, catalog_queryset

        course = self.courses[2]
        counts = {}
        for editorial in (False, True):
            set_flags(v1=True, editorial=editorial)
            url = reverse("course_detail", args=[course.pk])
            self.client.get(url)
            with CaptureQueriesContext(connection) as queries:
                response, html = self.html(url)
            counts[editorial] = len(queries)
        related = [item.pk for item in response.context["related_courses"]]
        expected = [item.pk for item in catalog_queryset(CatalogQuery()).exclude(pk=course.pk)[:3]]
        self.assertEqual(related, expected)
        self.assertNotIn(course.pk, related)
        self.assertNotIn("YOPIQ-KURS", html)
        self.assertIn("Boshqa kurslar", html)
        self.assertEqual(counts[True] - counts[False], 1, counts)

    def test_pricing_is_truthful_and_leads_to_course_choice(self):
        from courses.public_offer import billing_period_days
        from subscriptions.models import Plan, PlanFeature

        plan = Plan.objects.create(name="Guruh", price=290000, is_popular=True)
        PlanFeature.objects.create(plan=plan, name="Jonli darslar", is_included=True)
        PlanFeature.objects.create(plan=plan, name="Shaxsiy ustoz", is_included=False)
        Plan.objects.create(name="SOTUVDA-EMAS", price=1, is_available_for_purchase=False)
        response, html = self.html(reverse("subscriptions:pricing"))
        self.assertTemplateUsed(response, "frontend_v1/editorial/subscriptions/pricing.html")
        self.assertIn(f"{billing_period_days()} kunlik davr uchun", html)
        self.assertIn("Jonli darslar", html)
        self.assertIn("Shaxsiy ustoz (kiritilmagan)", html)
        self.assertNotIn("SOTUVDA-EMAS", html)
        # "Ommabop" PUB1.4a dalil darvozasigacha yo'q; narx kursga bog'liq deb da'vo qilinmaydi (Plan.price).
        self.assertNotIn("Ommabop", html)
        self.assertNotIn("Narx kursga bog", html)
        card = html[html.index('class="c-card p-public-price-card"'):]
        card = card[:card.index("</article>")]
        self.assertIn(f'href="{reverse("courses")}"', card)
        self.assertNotIn(reverse("register"), card)
        # Kurslar bandi bosh sahifa bilan bir tanlovdan (`home_courses`): eng yangi uchtasi.
        self.assertIn("KURS-4", html)
        self.assertNotIn("YOPIQ-KURS", html)


class EditorialJournalTests(TestCase):
    """PE5: Journal ro'yxati va maqola — canonical Blog konteksti, PII va mutation qoidalari saqlanadi."""

    def setUp(self):
        from django.utils import timezone

        from blog.models import BlogComment, BlogPost, BlogTag

        set_flags(v1=True, editorial=True)
        User = get_user_model()
        self.author = User.objects.create_user(
            "journal_login", email="journal@example.test", first_name="Dilnoza", last_name="Karimova"
        )
        self.reader = User.objects.create_user("reader_login", email="reader@example.test", password="x")
        self.tag = BlogTag.objects.create(name="Metodika")
        self.featured = BlogPost.objects.create(
            title="TANLANGAN-MAQOLA",
            author=self.author,
            excerpt="Tanlangan maqola qisqacha matni",
            body="<p>OWNER-BODY</p><script>INJECTION</script>",
            featured=True,
            allow_comments=True,
            status=BlogPost.STATUS_PUBLISHED,
            published_at=timezone.now(),
        )
        self.featured.tags.add(self.tag)
        self.story = BlogPost.objects.create(
            title="ODDIY-MAQOLA",
            author=self.author,
            excerpt="Oddiy maqola qisqacha matni",
            body="<p>Oddiy matn</p>",
            status=BlogPost.STATUS_PUBLISHED,
            published_at=timezone.now(),
        )
        self.story.tags.add(self.tag)
        BlogComment.objects.create(post=self.featured, user=self.author, content="OWNER-IZOH")

    def html(self, url, data=None):
        response = self.client.get(url, data or {})
        self.assertEqual(response.status_code, 200)
        return response, response.content.decode()

    def test_list_and_detail_use_editorial_markup_without_leaking_login_or_fake_metrics(self):
        from blog.models import BlogPostRead
        from django.utils import timezone

        listing, list_html = self.html(reverse("blog:list"))
        self.assertTemplateUsed(listing, "frontend_v1/editorial/blog/post_list.html")
        self.assertIn('class="p-public-spotlight"', list_html)
        self.assertIn('class="p-public-stories"', list_html)
        self.assertEqual(list_html.count(self.featured.get_absolute_url()), 1)
        self.assertIn("Dilnoza Karimova", list_html)
        self.assertNotIn("journal_login", list_html)
        self.assertNotIn("blog-runtime.js", list_html)
        for post in (self.featured, self.story):
            self.assertIn(f'<time datetime="{timezone.localtime(post.published_at).isoformat()}', list_html)

        detail, detail_html = self.html(self.featured.get_absolute_url())
        self.assertTemplateUsed(detail, "frontend_v1/editorial/blog/post_detail.html")
        for expected in ("p-public-byline", "DK", "Dilnoza Karimova", "OWNER-BODY", "OWNER-IZOH", "public.js"):
            self.assertIn(expected, detail_html)
        for absent in ("journal_login", "INJECTION", "blog-runtime.js", "ko‘rish"):
            self.assertNotIn(absent, detail_html)
        self.assertIn("p-public-media--atmos-2", detail_html)
        self.assertEqual(BlogPostRead.objects.count(), 0)

    def test_authenticated_reactions_and_comments_keep_the_existing_post_endpoints(self):
        self.client.force_login(self.reader)
        _, html = self.html(self.featured.get_absolute_url())
        self.assertIn(f'action="{reverse("blog:clap", args=[self.featured.slug])}"', html)
        self.assertIn(f'action="{reverse("blog:comment_create", args=[self.featured.slug])}"', html)
        self.assertIn('id="clap"', html)
        self.assertIn('id="comments"', html)

    def test_uploaded_cover_is_used_by_the_spotlight_and_article(self):
        import tempfile

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        with self.settings(MEDIA_ROOT=directory.name):
            self.featured.cover_image = SimpleUploadedFile(
                "journal-cover.png", real_png(), content_type="image/png"
            )
            self.featured.cover_alt_text = "Owner yuklagan Journal muqovasi"
            self.featured.save()
            _, list_html = self.html(reverse("blog:list"))
            _, detail_html = self.html(self.featured.get_absolute_url())
        for html in (list_html, detail_html):
            self.assertIn(self.featured.cover_image.url, html)
            self.assertIn('alt="Owner yuklagan Journal muqovasi"', html)
        spotlight = list_html[list_html.index('class="p-public-spotlight"'):]
        spotlight = spotlight[:spotlight.index("</article>")]
        self.assertNotIn('loading="lazy"', spotlight)

    def test_preview_keeps_the_editorial_frame_but_hides_mutations(self):
        from blog.models import BlogPost

        staff = get_user_model().objects.create_user(
            "journal_staff", email="staff@example.test", password="x", is_staff=True
        )
        draft = BlogPost.objects.create(
            title="QORALAMA-MAQOLA",
            author=self.author,
            body="<p>Qoralama</p>",
            status=BlogPost.STATUS_DRAFT,
        )
        self.client.force_login(staff)
        response, html = self.html(draft.get_absolute_url(), {"preview": "1"})
        self.assertTemplateUsed(response, "frontend_v1/editorial/blog/post_detail.html")
        self.assertIn("Ko‘rib chiqish", html)
        self.assertNotIn(reverse("blog:clap", args=[draft.slug]), html)
        self.assertNotIn(reverse("blog:comment_create", args=[draft.slug]), html)
        self.assertIn("no-store", response["Cache-Control"])
        self.assertIn('<meta name="robots" content="noindex, nofollow">', html)

    def test_editorial_templates_add_no_queries_to_the_v1_blog_contract(self):
        counts = {}
        for editorial in (False, True):
            set_flags(v1=True, editorial=editorial)
            self.client.logout()
            for name, url in (("list", reverse("blog:list")), ("detail", self.featured.get_absolute_url())):
                self.client.get(url)
                with CaptureQueriesContext(connection) as queries:
                    response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                counts[(name, editorial)] = len(queries)
        for name in ("list", "detail"):
            self.assertEqual(counts[(name, True)], counts[(name, False)], (name, counts))


class EditorialSitTests(TestCase):
    """PE6: SIT home, katalog, universitet va qo'llanma editorial ko'rinishi."""

    def setUp(self):
        from datetime import date

        from sit.models import (
            Announcement,
            KnowledgeArticle,
            University,
            UniversityDocument,
            UniversityFaculty,
            UniversityPreparationCourse,
            UniversityProgram,
            UniversityRequirement,
            UniversityServiceItem,
        )

        set_flags(v1=True, editorial=True)
        self.university = University.objects.create(
            name="EDITORIAL-UNIVERSITET",
            short_name="EDU",
            city="Istanbul",
            location_detail="Yevropa tomoni",
            university_type=University.UniversityType.PUBLIC,
            admission_status=University.AdmissionStatus.OPEN,
            admission_deadline=date(2027, 6, 30),
            academic_year="2027/2028",
            description="Owner yozgan universitet tavsifi.",
            tuition_from=1200,
            official_website="https://example.edu.tr/",
            source_url="https://example.edu.tr/admission",
            last_verified_on=date(2026, 10, 31),
            is_featured=True,
            is_published=True,
        )
        faculty = UniversityFaculty.objects.create(university=self.university, name="Muhandislik")
        UniversityProgram.objects.create(
            faculty=faculty,
            name="Dasturiy injiniring",
            degree_level=UniversityProgram.DegreeLevel.BACHELOR,
            language=UniversityProgram.Language.TURKISH,
            duration="4 yil",
            tuition_fee=1500,
        )
        UniversityPreparationCourse.objects.create(
            university=self.university, language="Turk tili", tuition_fee=900
        )
        UniversityRequirement.objects.create(university=self.university, text="OWNER-TALAB")
        UniversityDocument.objects.create(university=self.university, text="OWNER-HUJJAT")
        UniversityServiceItem.objects.create(university=self.university, text="OWNER-XIZMAT")
        Announcement.objects.create(
            title="OWNER-ELON",
            university=self.university,
            published_on=date(2026, 10, 31),
            show_on_home=True,
            is_published=True,
        )
        self.guide = KnowledgeArticle.objects.create(
            title="EDITORIAL-QOLLANMA",
            category="Qabul",
            excerpt="Owner yozgan qo‘llanma tavsifi.",
            body=(
                '<h2 id="owner" onclick="INJECTION()">Qabul <em>shartlari</em></h2>'
                '<p>OWNER-GUIDE-BODY</p><h2>Qabul shartlari</h2><script>INJECTION()</script>'
            ),
            is_featured=True,
            is_published=True,
            published_on=date(2026, 10, 31),
            source_url="https://example.gov.tr/guide",
            last_verified_on=date(2026, 10, 31),
        )

    def html(self, url, data=None):
        response = self.client.get(url, data or {})
        self.assertEqual(response.status_code, 200)
        return response, response.content.decode()

    def test_four_pages_use_editorial_templates_and_canonical_content(self):
        pages = (
            (reverse("sit:home"), "frontend_v1/editorial/sit/home.html", "p-public-feature"),
            (reverse("sit:university_list"), "frontend_v1/editorial/sit/university_list.html", "p-public-facets"),
            (self.university.get_absolute_url(), "frontend_v1/editorial/sit/university_detail.html", "p-public-offer-summary"),
            (self.guide.get_absolute_url(), "frontend_v1/editorial/sit/knowledge_detail.html", "p-public-doc"),
        )
        for url, template, marker in pages:
            with self.subTest(url=url):
                response, html = self.html(url)
                self.assertTemplateUsed(response, template)
                self.assertIn(marker, html)
                self.assertNotIn("AI tutor", html)
                self.assertNotIn("Shaxsiy ustoz", html)

        _, home = self.html(reverse("sit:home"))
        for expected in ("EDITORIAL-UNIVERSITET", "OWNER-ELON", "EDITORIAL-QOLLANMA"):
            self.assertIn(expected, home)

        _, listing = self.html(reverse("sit:university_list"))
        for name in ("q", "type", "city", "language", "level", "price", "status"):
            self.assertIn(f'name="{name}"', listing)
        self.assertIn('role="status"', listing)

        _, detail = self.html(self.university.get_absolute_url())
        for expected in ("Dasturiy injiniring", "OWNER-TALAB", "OWNER-HUJJAT", "OWNER-XIZMAT"):
            self.assertIn(expected, detail)
        self.assertLess(detail.index("p-public-offer-summary"), detail.index('id="qabul"'))
        self.assertIn("data-sit-help-unavailable", detail)
        self.assertNotIn("5 000", detail)

    def test_guide_toc_is_sanitized_unique_and_points_at_real_fragments(self):
        _, html = self.html(self.guide.get_absolute_url())

        for anchor in ("guide-qabul-shartlari", "guide-qabul-shartlari-2"):
            self.assertIn(f'href="#{anchor}"', html)
            self.assertIn(f'id="{anchor}"', html)
        self.assertNotIn('id="owner"', html)
        self.assertNotIn("onclick", html)
        self.assertNotIn("INJECTION", html)
        self.assertIn("OWNER-GUIDE-BODY", html)

    def test_uploaded_covers_are_lazy_on_cards_but_not_on_detail_pages(self):
        import tempfile

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        with self.settings(MEDIA_ROOT=directory.name):
            self.university.cover_image = SimpleUploadedFile("university.png", real_png(), content_type="image/png")
            self.university.save()
            self.guide.cover_image = SimpleUploadedFile("guide.png", real_png(), content_type="image/png")
            self.guide.save()
            _, listing = self.html(reverse("sit:university_list"))
            _, home = self.html(reverse("sit:home"))
            _, university_detail = self.html(self.university.get_absolute_url())
            _, guide_detail = self.html(self.guide.get_absolute_url())

        for html, url in ((listing, self.university.cover_image.url), (home, self.guide.cover_image.url)):
            image = html[html.index(url):html.index(url) + 180]
            self.assertIn('loading="lazy"', image)
            self.assertIn('alt=""', html[html.rfind("<img", 0, html.index(url)):html.index(url) + 180])
        for html, url in ((university_detail, self.university.cover_image.url), (guide_detail, self.guide.cover_image.url)):
            image = html[html.index(url):html.index(url) + 180]
            self.assertNotIn('loading="lazy"', image)

    def test_preview_is_private_unindexed_and_stays_in_editorial_frame(self):
        from datetime import date

        from sit.models import KnowledgeArticle, University

        staff = get_user_model().objects.create_user(
            "sit_editorial_staff", email="sit-staff@example.test", password="x", is_staff=True
        )
        draft_university = University.objects.create(
            name="QORALAMA-UNIVERSITET",
            short_name="QU",
            city="Ankara",
            source_url="https://example.edu.tr/draft",
            last_verified_on=date(2026, 10, 31),
        )
        draft_guide = KnowledgeArticle.objects.create(
            title="QORALAMA-QOLLANMA",
            category="Viza",
            body="<h2>Qoralama bo‘lim</h2><p>Matn</p>",
            source_url="https://example.gov.tr/draft",
            last_verified_on=date(2026, 10, 31),
        )
        self.client.force_login(staff)
        for item in (draft_university, draft_guide):
            response, html = self.html(item.get_absolute_url(), {"preview": "1"})
            with self.subTest(item=item):
                self.assertIn("Ko‘rib chiqish", html)
                self.assertIn('<meta name="robots" content="noindex, nofollow">', html)
                self.assertIn("no-store", response["Cache-Control"])
                self.assertIn(EDITORIAL_BASE, [template.name for template in response.templates])

    def test_truthful_empty_states_remain_visible(self):
        from sit.models import KnowledgeArticle, University

        University.objects.update(is_published=False)
        KnowledgeArticle.objects.update(is_published=False)
        _, home = self.html(reverse("sit:home"))
        _, listing = self.html(reverse("sit:university_list"))
        self.assertIn("Hozircha ochiq qabuldagi universitetlar yo‘q", home)
        self.assertIn("Hozircha qo‘llanmalar e’lon qilinmagan", home)
        self.assertIn("Natija topilmadi", listing)

    def test_editorial_templates_add_no_queries_to_the_v1_sit_contract(self):
        urls = (
            ("home", reverse("sit:home")),
            ("list", reverse("sit:university_list")),
            ("university", self.university.get_absolute_url()),
            ("guide", self.guide.get_absolute_url()),
        )
        counts = {}
        for editorial in (False, True):
            set_flags(v1=True, editorial=editorial)
            for name, url in urls:
                self.client.get(url)
                with CaptureQueriesContext(connection) as queries:
                    response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                counts[(name, editorial)] = len(queries)
        for name, _ in urls:
            self.assertEqual(counts[(name, True)], counts[(name, False)], (name, counts))


class EditorialLegalTests(TestCase):
    """PE7: published owner hujjati, safe TOC, D5 yorlig'i va halol 503."""

    def setUp(self):
        set_flags(v1=True, editorial=True)

    def publish_pages(self, *, content=None):
        from frontend.testing_legal import publish_legal

        content = content or "<h2>Birinchi bo‘lim</h2><p>Owner matni</p>"
        publish_legal("privacy", title="Maxfiylik siyosati", content=content)
        publish_legal("terms", title="Foydalanish shartlari", content=content)
        LegalPage.objects.create(page_type="faq", title="Savol-javob", content=content)

    def test_all_three_pages_use_the_editorial_document_template_and_d5_label(self):
        self.publish_pages()
        for name in ("privacy_policy", "terms_of_service", "faq_page"):
            with self.subTest(name=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, "frontend_v1/editorial/legal_page.html")
                self.assertContains(response, ">Savol-javob<")
                self.assertContains(response, 'aria-label="Mundarija"')
                self.assertContains(response, 'class="p-public-doc"')
                footer = response.content.decode().split("data-editorial-footer", 1)[1]
                self.assertIn(">Savol-javob<", footer)
                self.assertNotIn(">FAQ<", footer)
        privacy = self.client.get(reverse("privacy_policy"))
        self.assertContains(privacy, "Versiya 1.0")
        faq = self.client.get(reverse("faq_page"))
        self.assertContains(faq, "Yangilangan:")

    def test_d5_footer_label_does_not_replace_an_owner_label(self):
        from frontend.models import LandingNavItem

        self.publish_pages()
        rows = LandingNavItem.objects.filter(
            placement=LandingNavItem.Placement.FOOTER_LEGAL,
            key=LandingNavItem.LinkKey.FAQ,
        )
        if not rows.update(label="Owner savollari"):
            LandingNavItem.objects.create(
                placement=LandingNavItem.Placement.FOOTER_LEGAL,
                key=LandingNavItem.LinkKey.FAQ,
                label="Owner savollari",
                order=1,
            )
        response = self.client.get(reverse("faq_page"))
        footer = response.content.decode().split("data-editorial-footer", 1)[1]
        self.assertIn(">Owner savollari<", footer)
        self.assertNotIn(">Savol-javob<", footer)

    def test_toc_is_built_after_sanitizing_and_has_safe_unique_targets(self):
        from frontend.testing_legal import publish_legal

        publish_legal(
            "privacy",
            title="Maxfiylik",
            content=(
                '<h2 id="owner" onclick="PWNED()">Bir xil</h2>'
                "<h2>Bir <em>xil</em></h2><h2>你好</h2>"
                "<script>PWNED()</script><p style=\"color:red\">Xavfsiz matn</p>"
            ),
        )
        response = self.client.get(reverse("privacy_policy"))
        html = response.content.decode()
        anchors = (
            "legal-privacy-bir-xil",
            "legal-privacy-bir-xil-2",
            "legal-privacy-bolim-3",
        )
        for anchor in anchors:
            self.assertIn(f'href="#{anchor}"', html)
            self.assertIn(f'id="{anchor}"', html)
        article_start = html.index('<article class="c-card p-public-legal p-public-rich">')
        article_html = html[article_start:html.index("</article>", article_start)]
        for forbidden in ('id="owner"', "onclick", "PWNED", "<script", "style="):
            self.assertNotIn(forbidden, article_html)

    def test_document_without_h2_has_no_toc_but_keeps_owner_content(self):
        LegalPage.objects.create(
            page_type="faq",
            title="Savol-javob",
            content="<h3>Bitta savol</h3><p>Owner javobi</p>",
        )
        response = self.client.get(reverse("faq_page"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Owner javobi")
        self.assertNotContains(response, 'aria-label="Mundarija"')
        self.assertNotContains(response, 'class="p-public-doc"')

    def test_unpublished_pages_are_unindexed_no_store_and_have_no_toc(self):
        for name in ("privacy_policy", "terms_of_service", "faq_page"):
            with self.subTest(name=name), CaptureQueriesContext(connection) as queries:
                response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 503)
            self.assertIn("noindex", response["X-Robots-Tag"])
            self.assertIn("no-store", response["Cache-Control"])
            self.assertContains(response, "Sahifa hali e’lon qilinmagan", status_code=503)
            self.assertNotContains(response, 'aria-label="Mundarija"', status_code=503)
            writes = [
                query["sql"] for query in queries
                if query["sql"].lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE"))
            ]
            self.assertEqual(writes, [])

    def test_editorial_projection_adds_no_queries_to_the_v1_legal_contract(self):
        self.publish_pages()
        routes = ("privacy_policy", "terms_of_service", "faq_page")
        counts = {}
        for editorial in (False, True):
            set_flags(v1=True, editorial=editorial)
            for name in routes:
                self.client.get(reverse(name))
                with CaptureQueriesContext(connection) as queries:
                    response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
                counts[(name, editorial)] = len(queries)
        for name in routes:
            self.assertEqual(counts[(name, True)], counts[(name, False)], (name, counts))
