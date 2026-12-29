"""Lojuvard ichki ochiq sahifalar (`public_lojuvard_v1`).

Asosiy da'volar:
* flag yoqilganda hamma ochiq va kirish sahifasi lojuvard qobig'ida chiqadi, o'chirilganda oldingi ko'rinish qaytadi;
* bosh sahifa o'z flagida qoladi: bloklar yoqilmagan bo'lsa klassik bosh sahifa chiqadi;
* mazmun yo'qolmaydi: huquqiy matn, qo'llanma, dastur, izoh, filtr, `next` va CSRF;
* CALM ham huquqiy matn va qo'llanmani to'liq chizadi (kontekst faqat editorialga berilardi).
"""

from datetime import date
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.test import SimpleTestCase
from django.urls import reverse

from aicontrol.models import FeatureFlag
from frontend.models import SiteSettings
from frontend.test_public_a11y import A11yWorld
from sit.models import KnowledgeArticle

STYLESHEET = "frontend_v1/css/lojuvard.css"


def flag(slug, enabled=True):
    FeatureFlag.objects.update_or_create(slug=slug, defaults={"enabled": enabled})


class LojuvardWorld(A11yWorld):
    def setUp(self):
        super().setUp()
        self.renderer(True, False, True)
        KnowledgeArticle.objects.filter(pk=self.guide.pk).update(
            body="<h2>Hujjatlar</h2><p>Pasport</p><h2>Muddat</h2><p>Uch hafta</p>")

    def html(self, url, client=None):
        response = (client or self.client).get(url)
        self.assertEqual(response.status_code, 200, url)
        return response.content.decode()


class RendererTests(LojuvardWorld):
    def test_every_inner_page_uses_the_frame_and_turning_the_flag_off_restores_the_old_one(self):
        skip = {"home", "maintenance", "offline", "404"}
        pages = {name: url for name, url in self.guest_pages().items() if name not in skip}
        for name, url in pages.items():
            with self.subTest(page=name, flag="on"):
                self.assertIn(STYLESHEET, self.html(url))
        flag("public_lojuvard_v1", False)
        for name, url in pages.items():
            with self.subTest(page=name, flag="off"):
                self.assertNotIn(STYLESHEET, self.html(url))

    def test_the_flag_wins_over_calm_but_needs_v1(self):
        flag("platform_calm_v1")
        for name in ("courses", "login"):
            with self.subTest(page=name):
                page = self.html(reverse(name))
                self.assertIn(STYLESHEET, page)
                self.assertNotIn("calm", page)
        for slug in ("frontend_v1_public", "frontend_v1_auth"):
            flag(slug, False)
        for name in ("courses", "login"):
            with self.subTest(page=name, v1=False):
                self.assertNotIn(STYLESHEET, self.html(reverse(name)))

    def test_the_homepage_keeps_its_own_flag(self):
        self.assertTemplateUsed(self.client.get(reverse("home")), "frontend_v1/public/index.html")
        flag("public_home_blocks_v1")
        self.assertTemplateUsed(self.client.get(reverse("home")), "frontend_v1/home_blocks/index.html")

    def test_every_auth_route_renders_in_the_frame(self):
        flag("platform_calm_v1")
        for name, args in (("login", ()), ("register", ()), ("password_reset", ()), ("password_reset_done", ()),
                           ("password_reset_confirm", ("bad", "bad")), ("password_reset_complete", ())):
            with self.subTest(route=name):
                response = self.client.get(reverse(name, args=args))
                self.assertTemplateUsed(response, "frontend_v1/lojuvard/auth_base.html")
                self.assertIn("no-store", response["Cache-Control"])
        self.client.force_login(self.member)
        onboarding = self.client.get(reverse("onboarding_choice"))
        self.assertTemplateUsed(onboarding, "frontend_v1/lojuvard/auth_base.html")
        self.assertContains(onboarding, reverse("start_smart_onboarding"))
        self.assertContains(onboarding, "data-onboarding-skip")

    def test_a_message_is_shown_once_and_can_be_closed(self):
        self.client.post(reverse("register"), {"first_name": "Malika", "email": "malika@misol.uz",
                                               "password1": "Uzun-Parol-77", "password2": "Uzun-Parol-77"})
        page = self.html(reverse("onboarding_choice"))
        self.assertEqual(page.count("Hisobingiz tayyor."), 1)
        self.assertIn('data-notice="auto"', page)
        self.assertIn("data-notice-close", page)
        self.assertIn("js/notices.js", page)
        self.assertNotIn("notices.js", self.html(reverse("courses")))

    def test_dark_logo_is_used_only_where_the_background_is_navy(self):
        def show(**images):
            SiteSettings.objects.update_or_create(pk=SiteSettings.current().pk or 1, defaults=images)
            return self.html(reverse("courses")), self.html(reverse("login"))

        for page in show(logo_image="site/logo/och.png", logo_dark_image=""):
            self.assertNotIn("<source", page)
            self.assertNotRegex(page, r'class="(hb-header hb-header|lj-auth lj-auth)--navy')
        courses, login = show(logo_image="site/logo/och.png", logo_dark_image="site/logo/toq.png")
        for page in (courses, login):
            self.assertRegex(page, r'<source media="\(max-width:[^"]+" srcset="[^"]*toq\.png">\s*<img[^>]+och\.png')
            self.assertRegex(page, r'class="(hb-header hb-header|lj-auth lj-auth)--navy')
        self.assertRegex(courses.split("hb-footer__brand")[1], r'^[^>]*>\s*<img[^>]+toq\.png')

    def test_each_auth_page_has_its_own_form_and_keeps_the_script_hooks(self):
        login = self.html(reverse("login") + "?next=/courses/")
        for text in ("Email yoki username", "data-password-toggle", "data-auth-validate", "data-telegram-start",
                     'name="next" value="/courses/"', "lojuvard-auth.css", f'{reverse("register")}?next=%2Fcourses%2F'):
            self.assertIn(text, login)
        self.assertNotIn("css/auth.css", login)
        register = self.html(reverse("register") + "?next=/courses/")
        self.assertEqual(register.count("data-auth-toggle"), 2)
        for text in ('data-field="first_name"', "data-auth-form", 'data-activity-notice="register"',
                     f'{reverse("login")}?next=%2Fcourses%2F'):
            self.assertIn(text, register)
        self.assertIn("data-auth-form", self.html(reverse("password_reset")))
        # Uzun ma’lumot izohi yopiq qatorda turadi, lekin sahifadan yo‘qolmaydi.
        self.assertRegex(login, r'<details class="lj-more"><summary>[^<]+</summary><p[^>]*data-activity-notice="telegram_login"')
        # Huquqiy va yordam havolalari ham shu qatorda; forma ostida undan boshqa faqat o‘tish havolasi bor.
        fold = login.split('<details class="lj-more">')[1].split("</details>")[0]
        for name in ("terms_of_service", "privacy_policy", "faq_page"):
            self.assertIn(f'href="{reverse(name)}"', fold)
        self.assertLess(login.index("lj-auth__other"), login.index('class="lj-more"'))

    def test_auth_states_without_a_form_offer_the_next_step(self):
        flag("public_registration", False)
        closed = self.client.get(reverse("register"))
        self.assertTemplateUsed(closed, "frontend_v1/lojuvard/auth/register_closed.html")
        self.assertContains(closed, f'href="{reverse("courses")}"')
        self.assertNotContains(closed, "<form")
        with mock.patch("users.frontend_v1_auth.reset_delivery_available", return_value=False):
            unavailable = self.client.get(reverse("password_reset"))
        self.assertContains(unavailable, "data-reset-unavailable")
        self.assertNotContains(unavailable, "<form")
        broken = self.client.get(reverse("password_reset_confirm", args=("bad", "bad")))
        self.assertContains(broken, f'href="{reverse("password_reset")}"')
        self.assertNotContains(broken, "<form")


class ContentTests(LojuvardWorld):
    def test_documents_are_drawn_in_full(self):
        for calm in (False, True):
            flag("public_lojuvard_v1", not calm)
            flag("platform_calm_v1", calm)
            with self.subTest(calm=calm):
                guide = self.html(self.guide.get_absolute_url())
                for text in ("Hujjatlar", "Pasport", "Uch hafta"):
                    self.assertIn(text, guide)
                legal = self.client.get(reverse("privacy_policy"))
                self.assertTrue(legal.context["legal_document"].html)
                self.assertIn(str(legal.context["legal_document"].html), legal.content.decode())

    def test_university_programs_requirements_and_inquiry_link(self):
        self.university.requirements.create(text="Attestat va ilova")
        page = self.html(self.university.get_absolute_url())
        for text in ("Dasturlash", "Attestat va ilova", "data-sit-programs", "data-sit-panel", "sit-programs.js"):
            self.assertIn(text, page)
        link = reverse("sit:inquiry_create", args=[self.university.slug])
        self.assertEqual(link in page, self.university.application_help_enabled)

    def test_filters_keep_the_choice_and_say_when_nothing_matches(self):
        page = self.html(reverse("courses") + "?q=Turk&level=beginner")
        self.assertIn('value="Turk"', page)
        self.assertRegex(page, r'value="beginner"[^>]*checked')
        for url in (reverse("courses"), reverse("blog:list"), reverse("sit:university_list")):
            with self.subTest(url=url):
                empty = self.html(url + "?q=zzzzzz")
                self.assertIn('class="lj-empty"', empty)
                self.assertIn(f'href="{url}"', empty)

    def test_blog_post_keeps_the_comment_and_reaction_forms(self):
        self.client.force_login(self.member)
        page = self.html(self.post.get_absolute_url())
        self.assertIn("Foydali izoh", page)
        self.assertIn('name="content"', page)
        self.assertIn("csrfmiddlewaretoken", page)

    def test_footer_groups_fold_on_phones_and_stay_open_without_javascript(self):
        page = self.html(reverse("courses"))
        self.assertGreaterEqual(page.count('<details open data-footer-fold="one">'), 3)
        self.assertIn("public-header.js", page)

    def test_the_header_offers_login_with_a_return_path_or_the_cabinet(self):
        target = reverse("course_detail", args=[self.course.pk])
        guest = self.html(target)
        self.assertIn(f'{reverse("login")}?next={target}', guest)
        self.assertIn('aria-current="page"', guest)
        self.client.force_login(self.member)
        member = self.html(target)
        self.assertIn("O‘quv maydoni", member)
        self.assertNotIn(f'href="{reverse("register")}"', member)

    def test_login_errors_keep_the_typed_name_and_next(self):
        response = self.client.post(reverse("login"), {"username": "azo", "password": "xato-parol", "next": "/courses/"})
        self.assertEqual(response.status_code, 200)
        page = response.content.decode()
        self.assertIn('value="azo"', page)
        self.assertIn('name="next" value="/courses/"', page)
        self.assertNotIn("xato-parol", page)
        self.assertNotRegex(page, r"data-form-errors\s+hidden")

    def test_certificate_page_shows_only_the_minimal_projection(self):
        page = self.html(reverse("certificate_verify", args=[self.token]))
        self.assertIn('data-verify-state="verifiable"', page)
        self.assertIn("noindex", page)
        self.assertNotIn("AZ-A11Y-1", page)
        self.assertNotIn(reverse("login"), page)

    def test_university_dates_are_written_in_uzbek(self):
        self.university.admission_deadline = date(2027, 2, 27)
        self.university.save()
        self.assertIn("27-fevral, 2027", self.html(self.university.get_absolute_url()))


class StyleTests(SimpleTestCase):
    def test_phone_layout_and_reduced_motion_exist(self):
        css = (Path(settings.BASE_DIR) / "static" / STYLESHEET).read_text(encoding="utf-8")
        for rule in ("@media (max-width:640px)", "@media (max-width:1023px)", "prefers-reduced-motion", ".lj-buybar{position:sticky"):
            with self.subTest(rule=rule):
                self.assertIn(rule, css)
        self.assertEqual(css.count("{"), css.count("}"))
