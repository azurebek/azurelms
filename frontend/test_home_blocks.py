"""Bosh sahifa bloklari: sxema, nashr xizmati va ochiq sahifa."""
from copy import deepcopy
from decimal import Decimal
from io import BytesIO
import tempfile
from unittest.mock import patch

from PIL import Image
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import DatabaseError
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from aicontrol.models import FeatureFlag, SystemAuditEvent
from frontend import home_blocks, home_page
from frontend import home_service as service
from frontend.a11y_probe import probe
from frontend.models import HomePageImage, HomePageState, HomePageVersion, SiteSettings, TeamMember
from frontend.public_budgets import page_weight

# Gzip bayt: 2026-12-29 o'lchovi + ~10%. Ochiq sahifalarning umumiy chegarasidan (14 260 / 2 600) past.
CSS_BUDGET, JS_BUDGET = 12_000, 2_600  # telefon va planshet kompozitsiyasi bilan


def picture(color="blue"):
    output = BytesIO()
    Image.new("RGB", (4, 3), color=color).save(output, "PNG")
    return SimpleUploadedFile("photo.png", output.getvalue(), content_type="image/png")


def block(value, block_id):
    return next(item for item in value["blocks"] if item["id"] == block_id)


def edited(title="Yangi sarlavha", value=None):
    value = deepcopy(value or home_blocks.defaults())
    block(value, "hero")["fields"]["title"] = title
    return value


class SchemaTests(SimpleTestCase):
    def test_defaults_are_valid_publishable_and_stable(self):
        value = home_blocks.defaults()
        self.assertEqual(home_blocks.validate(value), value)
        self.assertEqual(home_blocks.problems(value), [])
        self.assertEqual(home_blocks.changes(value, value), [])

    def test_every_block_type_has_a_template_and_a_valid_new_block(self):
        from django.template.loader import get_template

        for spec in home_blocks.CATALOG:
            with self.subTest(spec["type"]):
                get_template(f"frontend_v1/home_blocks/blocks/{spec['type']}.html")
                if spec["source"] and not spec["source"]["route"].startswith("admin:"):
                    reverse(spec["source"]["route"])
                if spec["type"] not in {"hero", "announcement"}:
                    value = home_blocks.defaults()
                    value["blocks"] = [value["blocks"][0], home_blocks.new_block(spec["type"], "new")]
                    self.assertEqual(home_blocks.validate(value), value)

    def test_malformed_documents_are_rejected(self):
        def broken(change):
            value = home_blocks.defaults()
            change(value)
            return value

        cases = {
            "not a dict": [],
            "version": broken(lambda v: v.update(version=2)),
            "bool version": broken(lambda v: v.update(version=True)),
            "extra key": broken(lambda v: v.update(css="x")),
            "unknown type": broken(lambda v: v["blocks"][1].update(type="html")),
            "unhashable type": broken(lambda v: v["blocks"][1].update(type=[])),
            "unknown field": broken(lambda v: v["blocks"][1]["fields"].update(html="<b>")),
            "duplicate id": broken(lambda v: v["blocks"][1].update(id="hero")),
            "bad id": broken(lambda v: v["blocks"][1].update(id='x" onclick')),
            "second hero": broken(lambda v: v["blocks"].append(home_blocks.new_block("hero", "hero-2"))),
            "hidden hero": broken(lambda v: v["blocks"][0].update(visible=False)),
            "hero not first": broken(lambda v: v["blocks"].reverse()),
            "no hero": broken(lambda v: v["blocks"].pop(0)),
            "tone": broken(lambda v: v["blocks"][1].update(tone="red")),
            "free link": broken(lambda v: v["blocks"][0]["fields"].update(link="https://evil.test")),
            "long title": broken(lambda v: v["blocks"][0]["fields"].update(title="x" * 91)),
            "control char": broken(lambda v: v["blocks"][0]["fields"].update(title="a\x00b")),
            "row shape": broken(lambda v: v["blocks"][0]["fields"].update(words=[["bitta"]])),
            "image bool": broken(lambda v: v["blocks"][1]["fields"].update(image=True)),
            "too many": broken(lambda v: v["blocks"].extend(
                home_blocks.new_block("text", f"t-{n}") for n in range(home_blocks.MAX_BLOCKS))),
        }
        for name, value in cases.items():
            with self.subTest(name), self.assertRaises(home_blocks.HomeBlocksError):
                home_blocks.validate(value)

    def test_problems_block_only_visible_incomplete_blocks(self):
        value = home_blocks.defaults()
        value["blocks"].append(home_blocks.new_block("video", "video", title="Dars", url="https://evil.test/x"))
        value["blocks"].append(home_blocks.new_block("image_text", "photo", title="Rasm"))
        value["blocks"].append(home_blocks.new_block("text", "draft", visible=False))
        self.assertEqual({(item["block"], item["field"]) for item in home_blocks.problems(value)},
                         {("video", "url"), ("photo", "image")})

    def test_a_button_to_the_lead_form_needs_a_visible_form(self):
        value = home_blocks.defaults()
        block(value, "lead")["visible"] = False
        self.assertEqual([(item["block"], item["field"]) for item in home_blocks.problems(value)], [("hero", "link")])
        block(value, "hero")["fields"]["link"] = "courses"
        block(value, "hero")["fields"].update(link2="lead", button2="")  # yozuvsiz tugma saytda chiqmaydi
        self.assertEqual(home_blocks.problems(value), [])

    def test_dates_are_shown_with_uzbek_months(self):
        from datetime import date

        from frontend.templatetags.public_content import public_day

        self.assertEqual([public_day(date(2027, 1, 5)), public_day(date(2027, 8, 31)), public_day(None)],
                         ["5-yanvar", "31-avgust", ""])

    def test_youtube_accepts_only_youtube_addresses(self):
        for url in ("https://youtu.be/dQw4w9WgXcQ", "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=3"):
            self.assertEqual(home_blocks.youtube_id(url), "dQw4w9WgXcQ")
        for url in ("https://evil.test/watch?v=dQw4w9WgXcQ", "javascript:alert(1)", "", "https://youtu.be/short"):
            self.assertEqual(home_blocks.youtube_id(url), "")

    def test_changes_are_readable(self):
        before, after = home_blocks.defaults(), edited()
        block(after, "team")["visible"] = False
        after["blocks"].pop(1)
        after["blocks"].append(home_blocks.new_block("text", "text-1"))
        self.assertEqual(home_blocks.changes(before, after),
                         ["Bosh qism o‘zgardi", "Ustozlar yashirildi", "Matn: yangi blok", "Biz haqimizda o‘chirildi"])

    def test_wall_is_always_a_full_grid(self):
        for count in range(7):
            tiles = home_page.pattern_wall([["a", "b"]] * count)
            self.assertEqual(sum(2 if "uz" in tile else 1 for tile in tiles), 42)
            self.assertEqual(sum("uz" in tile for tile in tiles), count)


class ServiceCase(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_superuser("home-owner", email="home-owner@example.test")
        self.enterContext(self.settings(MEDIA_ROOT=self.enterContext(tempfile.TemporaryDirectory())))

    def publish(self, value, reason="Matn yangilandi"):
        state = service.save_draft(self.owner, value=value, revision=service.read_state(self.owner)["revision"])
        return service.publish(self.owner, revision=state["revision"], reason=reason, confirmed=True)


class ServiceTests(ServiceCase):
    def test_draft_stays_private_until_publish_and_history_restores_through_the_same_path(self):
        state = service.read_state(self.owner)
        self.assertFalse(HomePageState.objects.exists())  # o'qish yozmaydi
        state = service.save_draft(self.owner, value=edited("Birinchi"), revision=state["revision"])
        self.assertEqual(state["changes"], ["Bosh qism o‘zgardi"])
        self.assertEqual(service.read_published(), (0, home_blocks.defaults()))
        self.assertFalse(SystemAuditEvent.objects.exists())

        state = service.publish(self.owner, revision=state["revision"], reason="  Sinov  ", confirmed=True)
        self.assertEqual((state["changes"], state["published"]["number"]), ([], 1))
        self.assertEqual(service.read_published(), (1, edited("Birinchi")))
        event = SystemAuditEvent.objects.get()
        self.assertEqual((event.action, event.reason, event.actor), ("home_page.publish", "Sinov", self.owner))

        state = service.restore_version(self.owner, number=0, revision=state["revision"])
        self.assertEqual(service.read_published()[0], 1)  # hali faqat qoralamada
        service.publish(self.owner, revision=state["revision"], reason="Qaytarildi", confirmed=True)
        self.assertEqual(service.read_published(), (2, home_blocks.defaults()))
        self.assertEqual(list(HomePageVersion.objects.order_by("number").values_list("number", flat=True)), [0, 1, 2])

    def test_only_an_active_owner_can_read_or_write(self):
        users = get_user_model().objects
        staff = users.create_user("home-staff", email="home-staff@example.test", is_staff=True)
        gone = users.create_superuser("home-gone", email="home-gone@example.test")
        users.filter(pk=gone.pk).update(is_active=False)
        for actor in (staff, gone, None):
            calls = (
                lambda: service.read_state(actor), lambda: service.read_draft(actor),
                lambda: service.read_version(actor, 0),
                lambda: service.save_draft(actor, value=edited(), revision=0),
                lambda: service.discard_draft(actor, revision=0),
                lambda: service.restore_version(actor, number=0, revision=0),
                lambda: service.publish(actor, revision=0, reason="Sabab", confirmed=True),
                lambda: service.add_image(actor, picture(), "Ko'k rasm"),
            )
            for number, call in enumerate(calls):
                with self.subTest(actor=actor, call=number), self.assertRaises(PermissionDenied):
                    call()
        self.assertFalse(HomePageState.objects.exists() or HomePageImage.objects.exists())

    def test_stale_window_never_overwrites_but_a_lost_reply_can_be_repeated(self):
        first = service.save_draft(self.owner, value=edited("Bir"), revision=0)
        self.assertEqual(service.save_draft(self.owner, value=edited("Bir"), revision=0)["revision"], first["revision"])
        for call in (lambda: service.save_draft(self.owner, value=edited("Ikki"), revision=0),
                     lambda: service.discard_draft(self.owner, revision=0),
                     lambda: service.publish(self.owner, revision=0, reason="Sabab", confirmed=True)):
            with self.assertRaises(service.HomePageError) as caught:
                call()
            self.assertEqual((caught.exception.code, caught.exception.status), ("stale", 409))
        self.assertEqual(service.read_draft(self.owner), edited("Bir"))

    def test_publish_needs_reason_confirmation_and_complete_blocks(self):
        revision = service.save_draft(self.owner, value=edited(" "), revision=0)["revision"]
        for code, options in (("reason", {"reason": "  a ", "confirmed": True}),
                              ("confirm", {"reason": "Sabab", "confirmed": "on"}),
                              ("incomplete", {"reason": "Sabab", "confirmed": True})):
            with self.subTest(code), self.assertRaises(service.HomePageError) as caught:
                service.publish(self.owner, revision=revision, **options)
            self.assertEqual(caught.exception.code, code)
        self.assertFalse(HomePageVersion.objects.exists() or SystemAuditEvent.objects.exists())

    def test_publish_without_changes_writes_nothing(self):
        state = service.publish(self.owner, revision=0, reason="Sabab", confirmed=True)
        self.assertEqual(state["published"]["number"], 0)
        self.assertFalse(HomePageVersion.objects.exists() or SystemAuditEvent.objects.exists())

    def test_audit_failure_rolls_the_publish_back(self):
        revision = service.save_draft(self.owner, value=edited(), revision=0)["revision"]
        with patch("frontend.home_service.record_audit_event", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                service.publish(self.owner, revision=revision, reason="Sabab", confirmed=True)
        self.assertFalse(HomePageVersion.objects.exists())
        self.assertEqual(service.read_draft(self.owner), edited())

    def test_reverting_by_hand_clears_the_draft(self):
        state = service.save_draft(self.owner, value=edited(), revision=0)
        state = service.save_draft(self.owner, value=home_blocks.defaults(), revision=state["revision"])
        self.assertEqual(state["changes"], [])
        self.assertIsNone(HomePageState.objects.get().draft)

    def test_image_is_checked_deduplicated_and_must_exist_to_be_used(self):
        row = service.add_image(self.owner, picture(), " Ko'k   rasm ")
        self.assertEqual(row["alt"], "Ko'k rasm")
        self.assertEqual(service.add_image(self.owner, picture(), "Boshqa nom")["id"], row["id"])
        self.assertEqual(SystemAuditEvent.objects.filter(action="home_page.image").count(), 1)
        for upload, alt, code in ((picture("red"), "", "alt"), (None, "Rasm", "upload"),
                                  (SimpleUploadedFile("x.png", b"<svg onload=x>", content_type="image/png"), "Rasm", "upload")):
            with self.subTest(code), self.assertRaises(service.HomePageError) as caught:
                service.add_image(self.owner, upload, alt)
            self.assertEqual(caught.exception.code, code)
        value = home_blocks.defaults()
        block(value, "about")["fields"]["image"] = row["id"] + 100
        with self.assertRaises(service.HomePageError):
            service.save_draft(self.owner, value=value, revision=0)
        self.assertEqual(HomePageImage.objects.count(), 1)

    def test_public_read_survives_a_broken_record_or_database(self):
        self.publish(edited())
        with patch("frontend.home_service.HomePageState.objects.select_related", side_effect=DatabaseError), \
                self.assertLogs("frontend.home_service", "ERROR"):
            self.assertEqual(service.read_published(), (0, home_blocks.defaults()))


class PublicPageTests(ServiceCase):
    def setUp(self):
        super().setUp()
        for slug in ("frontend_v1_public", home_page.FLAG):
            FeatureFlag.objects.update_or_create(slug=slug, defaults={"enabled": True})

    def html(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        return response.content.decode()

    def test_page_shows_the_publication_and_never_the_draft(self):
        self.publish(edited("Nashrdagi sarlavha"))
        service.save_draft(self.owner, value=edited("Qoralama sarlavha"),
                           revision=service.read_state(self.owner)["revision"])
        html = self.html()
        self.assertIn("Nashrdagi sarlavha", html)
        self.assertNotIn("Qoralama sarlavha", html)
        self.assertEqual(probe(html), [])

    def test_order_visibility_and_escaping_come_from_the_document(self):
        value = edited("<script>x</script>")
        value["blocks"][-1], value["blocks"][-2] = value["blocks"][-2], value["blocks"][-1]
        block(value, "benefits")["visible"] = False
        self.publish(value)
        html = self.html()
        self.assertIn("&lt;script&gt;x&lt;/script&gt;", html)
        self.assertNotIn("<script>x", html)
        self.assertNotIn('data-home-block="benefits"', html)
        self.assertLess(html.index('data-home-block="lead"'), html.index('data-home-block="faq"'))

    def test_sourced_blocks_read_their_domain_and_empty_ones_stay_off_the_site(self):
        from subscriptions.models import Plan

        html = self.html()
        for name in ("team", "testimonials"):
            self.assertNotIn(f'data-home-block="{name}"', html)
        TeamMember.objects.create(name="Sinov Ustoz", role_1="Turk tili", bio="Tajriba")
        Plan.objects.create(name="Sinov tarifi", code="sinov", price=Decimal("250000"), description="x")
        html = self.html()
        self.assertIn("Sinov Ustoz", html)
        self.assertIn("Sinov tarifi", html)
        self.assertRegex(html, r"250\s000")

    def test_links_never_lead_to_a_closed_or_missing_place(self):
        value = home_blocks.defaults()
        block(value, "hero")["fields"].update(link="register", link2="telegram", button="Yozilish", button2="Kanalimiz")
        self.publish(value)
        FeatureFlag.objects.update_or_create(slug="public_registration", defaults={"enabled": False})
        SiteSettings.objects.update_or_create(pk=SiteSettings.current().pk or 1, defaults={"telegram_url": ""})
        html = self.html()
        self.assertNotIn(f'href="{reverse("register")}"', html)
        self.assertNotIn("Kanalimiz", html)

    def test_flag_off_or_v1_off_returns_the_previous_page(self):
        for slug in (home_page.FLAG, "frontend_v1_public"):
            FeatureFlag.objects.filter(slug=slug).update(enabled=False)
            with self.subTest(slug):
                self.assertTemplateNotUsed(self.client.get(reverse("home")), home_page.TEMPLATE)
            FeatureFlag.objects.filter(slug=slug).update(enabled=True)
        self.assertTemplateUsed(self.client.get(reverse("home")), home_page.TEMPLATE)

    def test_renderer_choice_is_one_query(self):
        with self.assertNumQueries(1):
            self.assertEqual(home_page.home_renderer(), home_page.FLAG)

    def test_page_is_light_local_and_indexable(self):
        html = self.html()
        weight = page_weight(html)
        self.assertEqual(weight["external"], [])
        self.assertLessEqual(weight["css"], CSS_BUDGET)
        self.assertLessEqual(weight["js"], JS_BUDGET)
        self.assertIn(home_blocks.defaults()["seo"]["description"], html)
        self.assertEqual(html.count("<h1"), 1)

    def test_query_count_does_not_grow_with_content(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        TeamMember.objects.create(name="Bir", role_1="Ustoz", bio="x")
        self.html()
        with CaptureQueriesContext(connection) as few:
            self.html()
        for number in range(5):
            TeamMember.objects.create(name=f"Yana {number}", role_1="Ustoz", bio="x")
        with CaptureQueriesContext(connection) as many:
            self.html()
        self.assertEqual(len(few), len(many))
