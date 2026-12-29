"""Bosh sahifa bloklarining o'qish proyeksiyasi va yagona chizuvchisi.

Ommaviy sahifa ham, egasining namunasi ham shu yerdan o'tadi — namunada
ko'ringan narsa saytdagi bilan bir xil shablondan chiqadi.

Blok ma'lumotni o'z domenidan so'raydi va faqat ko'rinadigan blok uchun:
yashirilgan blok so'rov ham yubormaydi. Ma'lumoti yo'q blok (masalan,
tasdiqlangan fikr yo'q) saytda chiqmaydi, namunada esa sababi aytiladi.
"""

from copy import copy
import re

from django.contrib import messages
from django.contrib.auth.models import AnonymousUser
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.cache import patch_cache_control
from django.utils.functional import cached_property

from core.flags import flag_enabled
from frontend import home_blocks, home_service, lead_service
from frontend.lead_service import LeadForm
from frontend.models import HomePageImage, SiteSettings, TeamMember
from frontend.public_content import LEGACY, classic_home_renderer, home_courses, renderer_with
from frontend.public_url_policy import public_nav_url
from users.auth_abuse import apply_throttle_headers, consume_home_lead

FLAG = "public_home_blocks_v1"
TEMPLATE = "frontend_v1/home_blocks/index.html"
GUIDE_LIMIT = 4
TESTIMONIAL_LIMIT = 6
STATISTIC_LIMIT = 4

ANCHORS = {"about": "haqida", "courses": "kurslar", "team": "ustozlar", "plans": "narxlar", "guides": "turkiya",
           "testimonials": "fikrlar", "faq": "savollar", home_blocks.LEAD: "ariza"}
LINK_ROUTES = {"pricing": "subscriptions:pricing", "courses": "courses", "register": "register", "sit": "sit:home",
               "about": "about", "blog": "blog:list"}
EMPTY_NOTES = {
    "team": "Ustozlar ro‘yxati bo‘sh.",
    "plans": "Sotuvdagi tarif yo‘q.",
    "guides": "Nashr qilingan qo‘llanma yo‘q.",
    "testimonials": "Roziligi tasdiqlangan fikr yo‘q.",
    "courses": "Faol kurs yo‘q.",
}

# Naqsh devori: 7 qator × 6 ustun. So'z ikki ustunni egallaydi; qolgani beshta naqshdan takrorlanadi.
_WALL_ROWS, _WALL_COLUMNS = 7, 6
_WALL_WORDS = {(1, 2): 0, (2, 0): 1, (3, 3): 2, (4, 1): 3, (5, 4): 4, (6, 1): 5}
_WALL_PLAN = (0, 1, 3, 4, 2, 0, 3, 0, 1, 1, 4, 3)
_LEVEL = re.compile(r"\b[ABC][12]\b")


def home_renderer():
    """Bosh sahifa uchun `FLAG` yoki umumiy renderer (legacy/V1/editorial/calm).

    Bayroqlar bitta so'rovda; yangi bosh sahifa ham V1 ochiq sahifalar yoqilgandagina ishlaydi.
    """
    renderer, flags = renderer_with(FLAG)
    return FLAG if flags[FLAG] and renderer != LEGACY else classic_home_renderer(flags)


def pattern_wall(words):
    tiles = []
    for row in range(_WALL_ROWS):
        column = 0
        while column < _WALL_COLUMNS:
            index = _WALL_WORDS.get((row, column))
            if index is not None and index < len(words):
                uzbek, turkish = words[index]
                tiles.append({"uz": uzbek, "tr": turkish})
                column += 2
                continue
            motif = _WALL_PLAN[((row // 2) * 3 + column // 2) % len(_WALL_PLAN)]
            turn = (180 if column % 2 else 270) if row % 2 else (90 if column % 2 else 0)
            tiles.append({"motif": motif, "turn": turn})
            column += 1
    return tiles


def level_code(course):
    """Kartadagi katta yozuv: kurs nomidagi daraja (`A1`), bo'lmasa daraja oralig'i."""
    match = _LEVEL.search(course.title.upper())
    if match:
        return match.group()
    return "–".join(_LEVEL.findall(course.get_level_display()))


class _Sources:
    """Bir sahifa ichida har domen ko'pi bilan bir marta o'qiladi."""

    def __init__(self, value):
        self.value = value

    @cached_property
    def images(self):
        ids = home_blocks.image_ids(self.value)
        return HomePageImage.objects.in_bulk(ids) if ids else {}

    @cached_property
    def courses(self):
        from courses.public_offer import build_offers

        courses = home_courses()
        offers = build_offers(courses)
        return [{"course": course, "offer": offers[course.pk], "level": level_code(course)} for course in courses]

    @cached_property
    def next_group(self):
        starts = [(row["offer"].next_start, row["level"]) for row in self.courses if row["offer"].starts_later]
        if not starts:
            return None
        start, level = min(starts)
        return {"start": start, "level": level}

    @cached_property
    def telegram(self):
        return public_nav_url(SiteSettings.current().telegram_url)

    def link(self, key):
        if key == home_blocks.LEAD:
            # Ariza bloki yashirilsa tugma bo'sh joyga emas, kurslarga olib boradi.
            return f"#{ANCHORS[key]}" if home_blocks.has_lead_form(self.value) else reverse("courses")
        if key == "telegram":
            return self.telegram
        if key == "register" and not flag_enabled("public_registration"):
            return reverse("courses")  # yopiq ro'yxatga olib bormaydi (menyudagi qoida bilan bir xil)
        return reverse(LINK_ROUTES[key])


def _load(block, sources, lead):
    """Blokning domendan olinadigan qismi: `{...}`; ro'yxat bo'sh bo'lsa blok bo'sh hisoblanadi."""
    kind, fields = block["type"], block["fields"]
    if kind == home_blocks.HERO:
        variant = fields["variant"]
        return {
            "href": sources.link(fields["link"]), "href2": sources.link(fields["link2"]),
            "next_group": sources.next_group if fields["next_group"] else None,
            "tiles": pattern_wall(fields["words"]) if variant == "pattern" else [],
            "image": sources.images.get(fields["image"]) if variant == "image" else None,
        }
    if kind == "about":
        from frontend.public_claims import verified_landing_statistics

        return {"image": sources.images.get(fields["image"]),
                "statistics": verified_landing_statistics(STATISTIC_LIMIT)}
    if kind == "courses":
        return {"items": sources.courses}
    if kind == "team":
        return {"items": list(TeamMember.objects.order_by("order", "id"))}
    if kind == "plans":
        from courses.public_offer import billing_period_days
        from subscriptions.catalog import purchase_plans

        return {"items": list(purchase_plans().prefetch_related("features")), "period_days": billing_period_days()}
    if kind == "guides":
        from sit.public import effective_articles

        return {"items": list(effective_articles().defer("body")[:GUIDE_LIMIT])}
    if kind == "testimonials":
        from frontend.public_claims import public_testimonials

        return {"items": public_testimonials(TESTIMONIAL_LIMIT)}
    if kind == home_blocks.LEAD:
        form = lead.get("form") or LeadForm(courses=[row["course"] for row in sources.courses])
        return {"form": form, "sent": lead.get("sent", False), "telegram": sources.telegram}
    if kind == "image_text":
        return {"image": sources.images.get(fields["image"])}
    if kind == "video":
        return {"youtube": home_blocks.youtube_id(fields["url"])}
    if "link" in fields:
        return {"href": sources.link(fields["link"])}
    return {}


def project(value, *, preview=False, lead=None):
    """Shablon chizadigan bloklar ro'yxati (faqat ko'rinadiganlari, hujjat tartibida)."""
    sources, blocks = _Sources(value), []
    for block in value["blocks"]:
        if not block["visible"]:
            continue
        data = _load(block, sources, lead or {})
        empty = "items" in data and not data["items"]
        if empty and not preview:
            continue
        blocks.append({
            "id": block["id"], "type": block["type"], "tone": block["tone"], "f": block["fields"], **data,
            "anchor": ANCHORS.get(block["type"], ""), "empty_note": EMPTY_NOTES[block["type"]] if empty else "",
            "template": f"frontend_v1/home_blocks/blocks/{block['type']}.html",
        })
    seen = set()
    for block in blocks:
        # Takrorlanadigan blokda (masalan ikkita savol-javob) langar faqat birinchisida.
        if block["anchor"] in seen:
            block["anchor"] = ""
        seen.add(block["anchor"])
    return blocks


def render_home(request, value, *, preview=False, lead=None, status=200):
    if preview:
        # Egasi saytni mehmon ko'zi bilan ko'radi: menyu va tugmalar ham mehmonniki.
        request = copy(request)
        request.user = AnonymousUser()
    response = render(request, TEMPLATE, {
        "blocks": project(value, preview=preview, lead=lead), "home_seo": value["seo"], "home_preview": preview,
        "frontend_v1_title": value["seo"]["title"] or "Bosh sahifa",
    }, status=status)
    patch_cache_control(response, private=True, no_store=True)
    return response


def render_published(request):
    return render_home(request, home_service.read_published()[1], lead={"sent": request.GET.get("ariza") == "yuborildi"})


def submit_lead(request):
    """Ochiq ariza formasi. Xatoda ayni sahifa kiritilgan matn bilan qaytadi; JavaScript shart emas."""
    anchor = f"{reverse('home')}#{ANCHORS[home_blocks.LEAD]}"
    value = home_service.read_published()[1] if home_renderer() == FLAG else None
    if value is None or not home_blocks.has_lead_form(value):
        if request.method == "POST":
            messages.error(request, "Ariza formasi hozir yopiq. Kurslar sahifasidan guruh tanlashingiz mumkin.")
        return redirect("home")
    if request.method != "POST":
        return redirect(anchor)
    form, decision = LeadForm(request.POST, courses=home_courses()), None
    if form.is_valid():
        if not form.cleaned_data["website"]:
            decision = consume_home_lead(request)
        if decision is None or decision.allowed:
            if decision:  # avtomatik to'ldirilgan ariza saqlanmaydi, lekin dasturga sezdirilmaydi
                lead_service.submit(**{key: form.cleaned_data[key] for key in ("name", "phone", "course")})
            return redirect(f"{reverse('home')}?ariza=yuborildi#{ANCHORS[home_blocks.LEAD]}")
        form.add_error(None, decision.message)
    response = render_home(request, value, lead={"form": form}, status=400)
    return apply_throttle_headers(response, decision) if decision else response
