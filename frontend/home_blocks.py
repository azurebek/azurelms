"""Bosh sahifa bloklari: katalog, standart mazmun va qat'iy tekshiruv.

Bitta hujjat `{"version", "seo", "blocks"}` — tartib ro'yxat tartibining o'zi.
Muharrir (JS) maydonlarni shu katalogdan chizadi, server esa xuddi shu
katalog bilan tekshiradi: yangi maydon yoki blok faqat shu yerda qo'shiladi.

Uch qoida:

* mazmun oddiy matn — HTML, CSS yoki erkin havola qabul qilinmaydi, tugma
  manzili ruxsat etilgan ro'yxatdan tanlanadi;
* kurs, narx, guruh sanasi, ustoz, qo'llanma, raqam va o'quvchi fikri bu yerda
  **yozilmaydi** — blok ularni o'z domenidan o'qiydi (`frontend/home_page.py`);
* `validate` — shakl va chegara (qoralama yarim yozilgan bo'lishi mumkin),
  `problems` — nashrga to'siq bo'ladigan kamchiliklar.
"""

from copy import deepcopy
import re
import unicodedata

VERSION = 1
MAX_BLOCKS = 30
HERO = "hero"
ANNOUNCEMENT = "announcement"
LEAD = "lead"

TONES = (("plain", "Oddiy"), ("soft", "Och ko‘k"), ("dark", "To‘q ko‘k"))
LINKS = (
    (LEAD, "Ariza formasi"),
    ("pricing", "Tariflar"),
    ("courses", "Kurslar"),
    ("register", "Ro‘yxatdan o‘tish"),
    ("telegram", "Telegram"),
    ("sit", "Turkiyada o‘qish"),
    ("about", "Biz haqimizda"),
    ("blog", "Blog"),
)
SEO_FIELDS = (
    {"key": "title", "label": "Google’dagi sarlavha", "kind": "text", "max": 70},
    {"key": "description", "label": "Google’dagi tavsif", "kind": "area", "max": 160},
)

_ID = re.compile(r"[a-z0-9][a-z0-9-]{0,31}")
_YOUTUBE = re.compile(
    r"https://(?:(?:www\.|m\.)?youtube\.com/(?:watch\?(?:[^#\s]*&)?v=|embed/|shorts/|live/)|youtu\.be/)([\w-]{11})(?:[?&#/]\S*)?",
    re.ASCII,
)


class HomeBlocksError(ValueError):
    def __init__(self, message, *, block=None, field=None):
        self.block, self.field = block, field
        super().__init__(message)


def _text(key, label, maximum=120, *, kind="text", required=False, default="", help=""):
    return {"key": key, "label": label, "kind": kind, "max": maximum, "required": required,
            "default": default, "help": help}


def _area(key, label, maximum=400, **options):
    return _text(key, label, maximum, kind="area", **options)


def _title(default="", **options):
    return _text("title", "Sarlavha", 120, required=True, default=default, **options)


def _link(key, label, default):
    return {"key": key, "label": label, "kind": "link", "default": default}


def _image(key="image", label="Rasm", *, help=""):
    return {"key": key, "label": label, "kind": "image", "default": None, "help": help}


def _rows(key, label, columns, maximum, *, required=False, help=""):
    return {"key": key, "label": label, "kind": "rows", "max": maximum, "required": required, "default": [],
            "columns": [{"label": name, "max": limit, "kind": kind} for name, limit, kind in columns], "help": help}


def _block(kind, label, hint, fields, *, once=False, toned=True, source=None):
    return {"type": kind, "label": label, "hint": hint, "fields": fields, "once": once, "toned": toned,
            "source": source}


def _source(text, route, label):
    return {"text": text, "route": route, "label": label}


CATALOG = (
    _block(ANNOUNCEMENT, "E’lon", "Sayt tepasidagi tasma", [
        _text("text", "E’lon matni", 140, required=True),
        _text("button", "Havola yozuvi", 40),
        _link("link", "Havola qayerga olib boradi", "pricing"),
    ], once=True, toned=False),
    _block(HERO, "Bosh qism", "Sarlavha, matn va tugmalar", [
        _text("title", "Sarlavha", 90, kind="area", required=True),
        _area("text", "Sarlavha ostidagi matn", 300),
        _text("button", "Asosiy tugma yozuvi", 40, required=True),
        _link("link", "Asosiy tugma qayerga olib boradi", "pricing"),
        _text("button2", "Ikkinchi tugma yozuvi", 40),
        _link("link2", "Ikkinchi tugma qayerga olib boradi", "courses"),
        {"key": "next_group", "label": "Keyingi guruh sanasini ko‘rsatish", "kind": "bool", "default": True,
         "help": "Sana guruhlar bo‘limidan olinadi. Ochiq guruh bo‘lmasa, bu qator chiqmaydi."},
        {"key": "variant", "label": "Yonidagi ko‘rinish", "kind": "choice", "default": "pattern",
         "options": [["pattern", "Naqsh va so‘zlar"], ["image", "Rasm"], ["text", "Faqat matn"]]},
        _image(help="“Rasm” ko‘rinishi tanlanganda chiqadi."),
        _rows("words", "Naqsh ichidagi so‘zlar", (("O‘zbekcha", 12, "text"), ("Turkcha", 12, "text")), 6,
              help="Bosilganda o‘zbekchasi turkchaga aylanadi."),
    ], once=True, toned=False),
    _block("about", "Biz haqimizda", "Rasm, matn va raqamlar", [
        _title(), _area("text", "Matn"), _image(),
    ], once=True, source=_source(
        "Raqamlar “Da’volar dalili”dan olinadi: faqat tasdiqlangani saytda chiqadi.",
        "backoffice_claim_evidence", "Raqamlarni ochish")),
    _block("benefits", "Afzalliklar", "Sarlavha va kartalar", [
        _title(),
        _rows("cards", "Kartalar", (("Karta sarlavhasi", 80, "text"), ("Matni", 240, "area")), 6, required=True),
    ]),
    _block("courses", "Kurslar", "Faol kurslar kartasi", [
        _title("Kurslar"), _area("text", "Matn"),
    ], once=True, source=_source(
        "Kurs nomi, darslar soni va qabul holati “Kurslar” bo‘limidan olinadi.",
        "backoffice_courses", "Kurslarni ochish")),
    _block("team", "Ustozlar", "Rasm, ism va qisqa matn", [
        _title("Ustozlar"), _area("text", "Matn"),
    ], once=True, source=_source(
        "Ustozlar ro‘yxati “Jamoa a’zolari”dan olinadi.",
        "admin:frontend_teammember_changelist", "Ustozlarni ochish")),
    _block("plans", "Narxlar", "Tarif kartalari", [
        _title("Narxlar"), _area("text", "Matn"),
    ], once=True, source=_source(
        "Narx bir joyda turadi: tarifni almashtirsangiz, bu yerda ham almashadi.",
        "backoffice_workspace_plans", "Tariflarni ochish")),
    _block("guides", "Turkiyada o‘qish", "Qo‘llanmalar kartasi", [
        _title("Turkiyada o‘qish"), _area("text", "Matn"),
    ], once=True, source=_source(
        "Nashr qilingan qo‘llanmalardan dastlabki to‘rttasi chiqadi.",
        "sit_backoffice:guides", "Qo‘llanmalarni ochish")),
    _block("testimonials", "O‘quvchilar fikri", "Rozilik bilan chiqqan fikrlar", [
        _title("O‘quvchilar fikri"),
    ], once=True, source=_source(
        "Fikr faqat o‘quvchining roziligi tasdiqlangach saytda chiqadi.",
        "backoffice_claim_evidence", "Fikrlarni ochish")),
    _block("faq", "Savol-javob", "Ochiladigan savollar", [
        _title("Savol-javob"),
        _rows("questions", "Savollar", (("Savol", 160, "text"), ("Javobi", 600, "area")), 20, required=True),
    ]),
    _block("image_text", "Rasm va matn", "Chapda rasm, yonida matn", [
        _title(), _area("text", "Matn", 1200), {**_image(), "required": True},
    ]),
    _block(LEAD, "Ariza formasi", "Ism, telefon va kurs", [
        _title("Birinchi darsingizga tayyormisiz?"), _area("text", "Matn", 240),
        _text("button", "Tugma yozuvi", 40, required=True, default="Ariza qoldirish"),
    ], once=True, source=_source(
        "Kelgan arizalar “Arizalar” bo‘limiga tushadi.", "backoffice_leads", "Arizalarni ochish")),
    _block("cta", "Chaqiriq", "Bitta gap va tugma", [
        _title(), _area("text", "Matn", 240),
        _text("button", "Tugma yozuvi", 40, required=True), _link("link", "Tugma qayerga olib boradi", "pricing"),
    ]),
    _block("video", "Video", "YouTube havolasi bilan", [
        _title(), {**_text("url", "YouTube havolasi", 200, required=True), "kind": "youtube"},
    ]),
    _block("text", "Matn", "Sarlavha va uzun matn", [
        _title(), _area("text", "Matn", 4000, required=True),
    ]),
)
BY_TYPE = {block["type"]: block for block in CATALOG}


def label_of(kind):
    return BY_TYPE[kind]["label"]


def new_block(kind, block_id, *, tone="plain", visible=True, **fields):
    spec = BY_TYPE[kind]
    values = {field["key"]: deepcopy(field["default"]) for field in spec["fields"]}
    unknown = set(fields) - set(values)
    if unknown:
        raise KeyError(unknown)
    values.update(fields)
    return {"id": block_id, "type": kind, "visible": visible, "tone": tone, "fields": values}


def defaults():
    """Birinchi nashrgacha ko'rinadigan mazmun. Sana, narx, joy soni kabi o'zgaruvchan da'vo yozilmaydi."""
    return {
        "version": VERSION,
        "seo": {"title": "Turk tili onlayn kurslari",
                "description": "O‘zbek tilida turk tili kurslari: jonli darslar, ustoz tekshiruvi va AI repetitor."},
        "blocks": [
            new_block(
                HERO, "hero", title="Turk tili, birinchi harfdan sertifikatgacha",
                text="Hammasi o‘zbek tilida tushuntiriladi: jadval bo‘yicha jonli darslar, ustoz tekshiradigan "
                     "vazifalar va istalgan payt savol beriladigan AI repetitor.",
                button="Guruhga yozilish", link=LEAD, button2="Kurslarni ko‘rish",
                words=[["ko‘z", "göz"], ["kitob", "kitap"], ["yo‘l", "yol"], ["bosh", "baş"], ["til", "dil"],
                       ["tosh", "taş"]]),
            new_block(
                "about", "about", title="Biz haqimizda",
                text="AzureLMS o‘zbek tilida so‘zlashuvchilarga turk tilini noldan sertifikatgacha o‘rgatadi. "
                     "Turkiyada o‘qish yoki ishlashni rejalashtirganlar uchun qilingan."),
            new_block(
                "benefits", "benefits", title="Darsdan keyin ham yolg‘iz qolmaysiz",
                cards=[["Qoida ona tilingizda", "Grammatika o‘zbek tilida, tanish so‘zlar orqali tushuntiriladi."],
                       ["Hammasi bitta kabinetda", "Jadval, materiallar, vazifa va natijalar bir joyda turadi."],
                       ["AI repetitor yordam beradi", "Darsdan tashqarida ham o‘zbek tilida savol bera olasiz."]]),
            new_block("courses", "courses"),
            new_block("team", "team"),
            new_block("plans", "plans", tone="soft",
                      text="Kartaga to‘laysiz va chek rasmini yuklaysiz. Administrator tasdiqlagach kurs ochiladi."),
            new_block("guides", "guides", title="Til tayyor bo‘lsa, yo‘l ham tayyor",
                      text="Turkiyada o‘qish bo‘yicha qo‘llanmalar: hujjatdan vizagacha, hammasi o‘zbek tilida."),
            new_block("testimonials", "testimonials"),
            new_block(
                "faq", "faq",
                questions=[
                    ["Turk tilini umuman bilmasam ham boshlasam bo‘ladimi?",
                     "Ha. Boshlang‘ich kurs alifbodan boshlanadi va hamma narsa o‘zbek tilida tushuntiriladi."],
                    ["Darslar qayerda o‘tadi?",
                     "Jonli darslar jadval bo‘yicha guruhning Telegram kanalida o‘tadi. Materiallar saytda qoladi."],
                    ["Qanday to‘layman?",
                     "Tarifni tanlab, kartaga o‘tkazasiz va chek rasmini yuklaysiz. Administrator tasdiqlagach kurs "
                     "ochiladi."]]),
            new_block(LEAD, "lead", text="Ism va raqamingizni qoldiring. Darajangizga mos guruhni birga tanlaymiz."),
        ],
    }


def _clean_text(value, limit, *, multiline):
    if type(value) is not str:
        return None
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    if len(value) > limit:
        return None
    if any(unicodedata.category(char) in {"Cc", "Cs"} and not (multiline and char == "\n") for char in value):
        return None
    return value


def _clean_field(field, value):
    """Me'yorlangan qiymat yoki `ValueError`."""
    kind = field["kind"]
    if kind in {"text", "area", "youtube"}:
        value = _clean_text(value, field["max"], multiline=kind == "area")
        if value is None:
            raise ValueError(f"ko‘pi bilan {field['max']} belgi, oddiy matn bo‘lsin")
        return value
    if kind == "bool":
        if type(value) is bool:
            return value
    elif kind == "link":
        if type(value) is str and value in dict(LINKS):
            return value
    elif kind == "choice":
        if type(value) is str and value in {option[0] for option in field["options"]}:
            return value
    elif kind == "image":
        if value is None or (type(value) is int and 1 <= value <= 9223372036854775807):
            return value
    elif kind == "rows":
        if type(value) is not list or len(value) > field["max"]:
            raise ValueError(f"ko‘pi bilan {field['max']} ta qator bo‘lsin")
        rows = []
        for row in value:
            if type(row) is not list or len(row) != len(field["columns"]):
                raise ValueError("qator shakli mos emas")
            rows.append([_clean_field({**column, "kind": column["kind"]}, cell)
                         for column, cell in zip(field["columns"], row)])
        return rows
    raise ValueError("qiymat ruxsat etilmagan")


def _clean_group(fields, values, *, prefix, block=None):
    known = {field["key"]: field for field in fields}
    if type(values) is not dict or set(values) - set(known):
        raise HomeBlocksError(f"{prefix}: maydonlar mos emas.", block=block)
    result = {}
    for key, field in known.items():
        # Katalogga keyin qo'shilgan maydon eski nashrda bo'lmaydi — standart qiymat oladi.
        if key not in values:
            result[key] = deepcopy(field.get("default", ""))
            continue
        try:
            result[key] = _clean_field(field, values[key])
        except ValueError as error:
            raise HomeBlocksError(f"{prefix}, {field['label']}: {error}.", block=block, field=key) from None
    return result


def validate(value):
    """Ajratilgan, me'yorlangan nusxa; shakli buzuq hujjat rad etiladi."""
    if (type(value) is not dict or set(value) != {"version", "seo", "blocks"}
            or type(value["version"]) is not int or value["version"] != VERSION or type(value["blocks"]) is not list):
        raise HomeBlocksError("Sahifa shakli mos emas. Muharrirni qayta oching.")
    if len(value["blocks"]) > MAX_BLOCKS:
        raise HomeBlocksError(f"Sahifada ko‘pi bilan {MAX_BLOCKS} ta blok bo‘ladi.")
    result = {"version": VERSION, "seo": _clean_group(SEO_FIELDS, value["seo"], prefix="Google matni"), "blocks": []}
    seen_ids, seen_types = set(), set()
    for raw in value["blocks"]:
        if (type(raw) is not dict or set(raw) != {"id", "type", "visible", "tone", "fields"}
                or type(raw["type"]) is not str or raw["type"] not in BY_TYPE or type(raw["visible"]) is not bool
                or type(raw["id"]) is not str or not _ID.fullmatch(raw["id"]) or raw["id"] in seen_ids
                or type(raw["tone"]) is not str or raw["tone"] not in dict(TONES)):
            raise HomeBlocksError("Blok shakli mos emas. Muharrirni qayta oching.")
        spec = BY_TYPE[raw["type"]]
        if spec["once"] and raw["type"] in seen_types:
            raise HomeBlocksError(f"{spec['label']} bloki sahifada bitta bo‘ladi.", block=raw["id"])
        seen_ids.add(raw["id"])
        seen_types.add(raw["type"])
        result["blocks"].append({
            "id": raw["id"], "type": raw["type"], "visible": raw["visible"],
            "tone": raw["tone"] if spec["toned"] else "plain",
            "fields": _clean_group(spec["fields"], raw["fields"], prefix=spec["label"], block=raw["id"]),
        })
    kinds = [block["type"] for block in result["blocks"]]
    pinned = [kind for kind in (ANNOUNCEMENT, HERO) if kind in kinds]
    # Bosh qism sahifaning yagona <h1>'i va menyu uning ustida turadi: u doim bor, ochiq va tepada.
    if HERO not in kinds or kinds[:len(pinned)] != pinned or not result["blocks"][kinds.index(HERO)]["visible"]:
        raise HomeBlocksError("Bosh qism doim ko‘rinadi va sahifa tepasida turadi.")
    return result


def image_ids(value):
    return {block["fields"][field["key"]] for block in value["blocks"] for field in BY_TYPE[block["type"]]["fields"]
            if field["kind"] == "image" and block["fields"][field["key"]] is not None}


def youtube_id(url):
    match = _YOUTUBE.fullmatch((url or "").strip())
    return match.group(1) if match else ""


def has_lead_form(value):
    """Ariza formasi saytda ochiqmi: ko'rinadigan ariza bloki bor."""
    return any(block["type"] == LEAD and block["visible"] for block in value["blocks"])


def problems(value):
    """Nashrga to'siqlar: `[{"block", "field", "message"}]`. Yashirin blok tekshirilmaydi."""
    found, lead_open = [], has_lead_form(value)
    for block in value["blocks"]:
        if not block["visible"]:
            continue
        spec, fields = BY_TYPE[block["type"]], block["fields"]

        def report(field, message):
            found.append({"block": block["id"], "field": field["key"],
                          "message": f"{spec['label']}: {message}"})

        for field in spec["fields"]:
            item = fields[field["key"]]
            name = field["label"].lower()
            if field["kind"] == "rows":
                if field["required"] and not item:
                    report(field, f"{name} ro‘yxati bo‘sh.")
                elif any(not cell.strip() for row in item for cell in row):
                    report(field, f"{name} ichida to‘ldirilmagan qator bor.")
            elif field["kind"] == "link":
                button = "button" + field["key"].removeprefix("link")
                if item == LEAD and not lead_open and fields[button].strip():
                    report(field, "tugma ariza formasiga olib boradi, lekin sahifada ariza bloki yo‘q yoki yashirilgan.")
            elif field["kind"] == "image":
                if item is None and (field.get("required") or (block["type"] == HERO and fields["variant"] == "image")):
                    report(field, "rasm tanlanmagan.")
            elif field.get("required") and not item.strip():
                report(field, f"{name} yozilmagan.")
            elif field["kind"] == "youtube" and not youtube_id(item):
                report(field, "YouTube havolasi noto‘g‘ri.")
    return found


def changes(before, after):
    """Ikki hujjat farqi — egasi o'qiydigan qisqa qatorlar."""
    if before == after:
        return []
    lines = []
    if before["seo"] != after["seo"]:
        lines.append("Google’dagi matn o‘zgardi")
    old = {block["id"]: block for block in before["blocks"]}
    new = {block["id"]: block for block in after["blocks"]}
    for block_id, block in new.items():
        label, previous = label_of(block["type"]), old.get(block_id)
        if previous is None or previous["type"] != block["type"]:
            lines.append(f"{label}: yangi blok")
        elif previous["visible"] != block["visible"]:
            lines.append(f"{label} {'ochildi' if block['visible'] else 'yashirildi'}")
        elif previous != block:
            lines.append(f"{label} o‘zgardi")
    lines += [f"{label_of(block['type'])} o‘chirildi" for block_id, block in old.items()
              if block_id not in new or new[block_id]["type"] != block["type"]]
    kept_before = [block["id"] for block in before["blocks"] if block["id"] in new]
    kept_after = [block["id"] for block in after["blocks"] if block["id"] in old]
    if kept_before != kept_after:
        lines.append("Bloklar tartibi almashdi")
    return lines
