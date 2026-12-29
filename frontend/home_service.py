"""Bosh sahifa bloklarining yagona yozuv yo'li: qoralama → nashr → tarix.

Uch qoida:

* ommaga faqat nashr ko'rinadi; qoralama faqat egasining namunasida;
* har yozuv `revision` (CAS) bilan: eskirgan oyna yangi ishni bosib ketmaydi;
* nashr — o'zgarmas surat, sabab va audit bilan. Tarixdan qaytarish avval
  qoralamaga tushadi va o'sha nashr yo'lidan o'tadi — ikkinchi yo'l yo'q.

Qoralama saqlash auditga yozilmaydi: muharrir matn terilganda o'zi saqlaydi,
jurnal esa saytni o'zgartirgan qarorlar uchun.
"""

import hashlib
import logging
import unicodedata

from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import DatabaseError, IntegrityError, transaction

from core.audit import record_audit_event
from core.upload_validation import validate_upload
from frontend import home_blocks
from frontend.models import HomePageImage, HomePageState, HomePageVersion

logger = logging.getLogger(__name__)

HISTORY_LIMIT = 20
IMAGE_LIMIT = 60
EXTENSIONS = {"jpeg": "jpg", "png": "png", "webp": "webp", "gif": "gif"}


class HomePageError(Exception):
    def __init__(self, message, *, code="invalid", status=400, details=None):
        self.message, self.code, self.status, self.details = message, code, status, details
        super().__init__(message)


def _owner(actor):
    """Sessiya eskirgan bo'lishi mumkin — huquq har safar bazadan o'qiladi."""
    current = get_user_model().objects.filter(pk=getattr(actor, "pk", None), is_active=True, is_superuser=True).first()
    if current is None:
        raise PermissionDenied
    return current


def _state(*, lock=False):
    states = HomePageState.objects
    if lock:
        HomePageState.objects.get_or_create(pk=1)
        states = states.select_for_update()
    # `select_related` qulflashga nullable JOIN qo'shardi (PostgreSQL rad etadi) — nashr alohida o'qiladi.
    return states.filter(pk=1).first() or HomePageState(pk=1)


def _published_value(state):
    return home_blocks.validate(state.published.value) if state.published_id else home_blocks.defaults()


def read_published():
    """Ommaviy o'qish: `(nashr raqami, hujjat)`. Baza yoki shakl xatosida sahifa standart mazmunda qoladi."""
    try:
        state = HomePageState.objects.select_related("published").filter(pk=1).first() or HomePageState(pk=1)
        return (state.published.number if state.published_id else 0), _published_value(state)
    except (DatabaseError, home_blocks.HomeBlocksError):
        logger.exception("Bosh sahifa nashri o'qilmadi, standart mazmun ko'rsatildi")
        return 0, home_blocks.defaults()


def read_draft(actor):
    _owner(actor)
    state = _state()
    return home_blocks.validate(state.draft) if state.draft is not None else _published_value(state)


def read_version(actor, number):
    _owner(actor)
    version = HomePageVersion.objects.filter(number=number).first()
    if version is None:
        raise HomePageError("Tarixdagi nashr topilmadi.", code="not_found", status=404)
    return home_blocks.validate(version.value)


def _image_row(item):
    return {"id": item.pk, "url": item.image.url, "alt": item.alt}


def _projection(state):
    published = _published_value(state)
    draft = home_blocks.validate(state.draft) if state.draft is not None else published
    # Oxirgi rasmlar va qoralamada ishlatilgan eskilari — tanlangan rasm ro'yxatdan tushib qolmasin.
    recent = list(HomePageImage.objects.all()[:IMAGE_LIMIT])
    missing = home_blocks.image_ids(draft) - {item.pk for item in recent}
    images = recent + list(HomePageImage.objects.filter(pk__in=missing)) if missing else recent
    return {
        "revision": state.revision,
        "value": draft,
        "changes": home_blocks.changes(published, draft),
        "problems": home_blocks.problems(draft),
        "published": {"number": state.published.number if state.published_id else 0,
                      "created_at": state.published.created_at.isoformat() if state.published_id else None},
        "history": [{"number": item.number, "reason": item.reason, "changes": item.changes, "actor": item.actor_label,
                     "created_at": item.created_at.isoformat()}
                    for item in HomePageVersion.objects.defer("value")[:HISTORY_LIMIT]],
        "images": [_image_row(item) for item in images],
    }


def read_state(actor):
    """Muharrir holati. O'qish hech narsa yozmaydi."""
    _owner(actor)
    return _projection(_state())


def _checked(value):
    try:
        value = home_blocks.validate(value)
    except home_blocks.HomeBlocksError as error:
        raise HomePageError(str(error), code="validation",
                            details={"block": error.block, "field": error.field}) from error
    wanted = home_blocks.image_ids(value)
    if wanted and HomePageImage.objects.filter(pk__in=wanted).count() != len(wanted):
        raise HomePageError("Tanlangan rasm topilmadi. Rasmni qayta tanlang.", code="validation")
    return value


def _expect(state, revision):
    if type(revision) is not int or revision != state.revision:
        raise HomePageError("Bosh sahifa boshqa oynada o‘zgargan. Yangi holatni oching, keyin davom eting.",
                            code="stale", status=409)


def _write_draft(state, value):
    published = _published_value(state)
    draft = None if value == published else value
    if draft == state.draft:
        return
    state.draft = draft
    state.revision += 1
    state.save(update_fields=["draft", "revision", "updated_at"])


@transaction.atomic
def save_draft(actor, *, value, revision):
    _owner(actor)
    value = _checked(value)
    state = _state(lock=True)
    current = state.draft if state.draft is not None else _published_value(state)
    # Javobi yo'qolgan so'rovning takrori: mazmun allaqachon shu — xato emas.
    if value != current:
        _expect(state, revision)
        _write_draft(state, value)
    return _projection(state)


@transaction.atomic
def discard_draft(actor, *, revision):
    _owner(actor)
    state = _state(lock=True)
    _expect(state, revision)
    _write_draft(state, _published_value(state))
    return _projection(state)


@transaction.atomic
def restore_version(actor, *, number, revision):
    """Tarixdagi nashrni qoralamaga qo'yadi; saytga chiqishi uchun nashr qilinadi."""
    if type(number) is not int:
        raise HomePageError("Tarixdagi nashr topilmadi.", code="not_found", status=404)
    value = _checked(read_version(actor, number))
    state = _state(lock=True)
    _expect(state, revision)
    _write_draft(state, value)
    return _projection(state)


def _reason(value):
    if (type(value) is not str or not 3 <= len(value.strip()) <= 240
            or any(unicodedata.category(char) in {"Cc", "Cs"} for char in value)):
        raise HomePageError("O‘zgarish sababini 3–240 belgida yozing.", code="reason")
    return value.strip()


@transaction.atomic
def publish(actor, *, revision, reason, confirmed, request=None):
    actor = _owner(actor)
    reason = _reason(reason)
    if confirmed is not True:
        raise HomePageError("Saytga chiqarishni tasdiqlang.", code="confirm")
    state = _state(lock=True)
    _expect(state, revision)
    if state.draft is None:
        return _projection(state)
    value = _checked(state.draft)
    blockers = home_blocks.problems(value)
    if blockers:
        raise HomePageError(blockers[0]["message"], code="incomplete", details=blockers[0])
    before = _published_value(state)
    if state.published_id is None:
        # Kod standarti keyin o'zgarsa ham birinchi nashrdan oldingi ko'rinish tarixda qoladi.
        state.published = HomePageVersion.objects.create(number=0, value=before, reason="Boshlang‘ich ko‘rinish")
    previous = state.published.number
    lines = home_blocks.changes(before, value)
    version = HomePageVersion.objects.create(number=previous + 1, value=value, changes=lines, reason=reason,
                                             actor=actor, actor_label=actor.username)
    state.published, state.draft = version, None
    state.revision += 1
    state.save(update_fields=["published", "draft", "revision", "updated_at"])
    record_audit_event(action="home_page.publish", actor=actor, request=request, target=version,
                       target_label="Bosh sahifa bloklari", reason=reason,
                       before={"version": previous}, after={"version": version.number, "changes": "; ".join(lines)})
    return _projection(state)


def add_image(actor, upload, alt, *, request=None):
    """Tekshirilgan rasmni saqlaydi. Ayni fayl qayta yuklansa — mavjud yozuv qaytadi."""
    actor = _owner(actor)
    alt = " ".join((alt or "").split())
    if not 3 <= len(alt) <= 160:
        raise HomePageError("Rasmda nima borligini 3–160 belgida yozing.", code="alt")
    if upload is None:
        raise HomePageError("Avval rasmni tanlang.", code="upload")
    try:
        kind = validate_upload(upload, profile="image")
        forms.ImageField().clean(upload)
    except ValidationError as error:
        raise HomePageError(" ".join(error.messages), code="upload") from error
    checksum = hashlib.sha256()
    for chunk in upload.chunks():
        checksum.update(chunk)
    upload.seek(0)
    digest = checksum.hexdigest()
    existing = HomePageImage.objects.filter(checksum=digest).first()
    if existing is not None:
        return _image_row(existing)
    storage = HomePageImage._meta.get_field("image").storage
    path = storage.save(f"landing/blocks/{digest[:32]}.{EXTENSIONS[kind]}", upload)
    try:
        with transaction.atomic():
            item = HomePageImage.objects.create(image=path, alt=alt, checksum=digest)
            record_audit_event(action="home_page.image", actor=actor, request=request, target=item,
                               target_label="Bosh sahifa rasmi", reason="Bosh sahifa uchun rasm yuklandi.",
                               after={"alt": alt})
    except IntegrityError:
        # Ayni fayl parallel yuklangan: faqat shu so'rov yozgan nusxa olib tashlanadi.
        storage.delete(path)
        return _image_row(HomePageImage.objects.get(checksum=digest))
    except Exception:
        storage.delete(path)
        raise
    return _image_row(item)
