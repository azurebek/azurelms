"""Bosh sahifadagi arizalarning yagona yozuv yo'li: yuborish → holat → o'chirish.

Ariza — ism, telefon va kurs. Hisob ochilmaydi, guruhga avtomatik qo'shilmaydi:
"Guruhga yozildi" xodimning belgisi, a'zolik esa odatdagi yo'ldan o'tadi.

Uch qoida:

* telefon va ism faqat shu jadvalda: audit, bildirishnoma va Telegram xabariga chiqmaydi;
* takror bosish yangi ariza ochmaydi — bitta raqam va kurs bo'yicha bitta `yangi`
  ariza bo'ladi, buni baza cheklovi ushlaydi;
* har o'zgarish `revision` bilan: eskirgan oyna boshqaning yozuvini bosib ketmaydi.
"""

import re

from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from core.audit import record_audit_event
from core.backoffice_capabilities import LEARNER_PII_VIEW, has_capability
from frontend.models import HomeLead
from users.models import Notification

NOTICE_VERSION = "lead-v1"
Status = HomeLead.Status
OPEN_STATUSES = (Status.NEW, Status.CONTACTED)
# "Yangi"ga qaytarilmaydi: u faqat hali hech kim ko'rmagan ariza.
STAFF_STATUSES = tuple(status for status in Status if status != Status.NEW)

_PHONE_TEXT = re.compile(r"[\d\s()+.\-]+", re.ASCII)
_PHONE = re.compile(r"\+(?:998\d{9}|(?!998)[1-9]\d{9,14})", re.ASCII)


class LeadError(Exception):
    def __init__(self, message, *, status=400):
        self.message, self.status = message, status
        super().__init__(message)


def clean_phone(raw):
    """`+998901234567` ko'rinishi yoki bo'sh satr."""
    from bot.services import normalize_phone  # raqam qoidasi bitta: botdagi ro'yxat bilan bir xil

    raw = (raw or "").strip()
    if not _PHONE_TEXT.fullmatch(raw):
        return ""
    phone = normalize_phone(raw)
    return phone if _PHONE.fullmatch(phone) else ""


class LeadForm(forms.Form):
    name = forms.CharField(
        label="Ismingiz", max_length=80, widget=forms.TextInput(attrs={"autocomplete": "name"}),
        error_messages={"required": "Ismingizni yozing.", "max_length": "Ism 80 belgidan oshmasin."})
    phone = forms.CharField(
        label="Telefon raqamingiz", max_length=30,
        widget=forms.TextInput(attrs={"type": "tel", "autocomplete": "tel", "placeholder": "+998 90 123 45 67"}),
        error_messages={"required": "Telefon raqamingizni yozing.", "max_length": "Raqam juda uzun."})
    course = forms.ChoiceField(
        label="Kurs", required=False,
        error_messages={"invalid_choice": "Bu kurs hozir ochiq emas. Boshqasini tanlang."})
    # Odam ko'rmaydigan maydon: uni faqat avtomatik to'ldiruvchi dastur yozadi.
    website = forms.CharField(
        label="Bu maydonni bo‘sh qoldiring", required=False, max_length=200,
        widget=forms.TextInput(attrs={"autocomplete": "off", "tabindex": "-1"}))

    def __init__(self, *args, courses, **kwargs):
        super().__init__(*args, auto_id="lead-%s", label_suffix="", **kwargs)
        self._courses = {str(course.pk): course for course in courses}
        self.fields["course"].choices = [
            *((key, course.title) for key, course in self._courses.items()), ("", "Darajamni bilmayman")]

    def clean_name(self):
        name = " ".join(self.cleaned_data["name"].split())
        if not any(char.isalpha() for char in name):
            raise forms.ValidationError("Ismingizni harflar bilan yozing.")
        return name

    def clean_phone(self):
        phone = clean_phone(self.cleaned_data["phone"])
        if not phone:
            raise forms.ValidationError("Raqamni to‘liq yozing. Masalan: +998 90 123 45 67.")
        return phone

    def clean_course(self):
        return self._courses.get(self.cleaned_data["course"])


@transaction.atomic
def submit(*, name, phone, course=None):
    """Ariza va u yangi ochilganmi. Raqam va kurs takrorlansa, turgan ariza qaytadi."""
    lead, created = HomeLead.objects.get_or_create(
        phone=phone, course_label=course.title if course else "", status=Status.NEW,
        defaults={"name": name, "course": course, "notice_version": NOTICE_VERSION})
    if created:
        for owner in get_user_model().objects.filter(is_active=True, is_superuser=True):
            Notification.objects.create(
                recipient=owner, external_key=f"home-lead-{lead.public_id}", title="Saytdan yangi ariza keldi",
                message="Ism va raqamni boshqaruv panelida ko‘ring.",
                url=f"{reverse('backoffice_leads')}?ariza={lead.public_id}",
                category=Notification.CATEGORY_SYSTEM)
    return lead, created


def _locked(actor, public_id, revision):
    if not has_capability(actor, LEARNER_PII_VIEW):
        raise PermissionDenied
    lead = HomeLead.objects.select_for_update().filter(public_id=public_id).first()
    if lead is None:
        raise LeadError("Ariza topilmadi. U o‘chirilgan bo‘lishi mumkin.", status=404)
    if lead.revision != revision:
        raise LeadError("Ariza boshqa oynada o‘zgargan. Yangi holatini ko‘rib, qayta urinib ko‘ring.", status=409)
    return lead


@transaction.atomic
def update(actor, *, public_id, revision, note, status="", request=None):
    lead = _locked(actor, public_id, revision)
    note = note.replace("\r\n", "\n").replace("\x00", "").strip()
    if len(note) > HomeLead.NOTE_MAX:
        raise LeadError(f"Eslatma {HomeLead.NOTE_MAX} belgidan oshmasin.")
    if status and status not in STAFF_STATUSES:
        raise LeadError("Bu holatni tanlab bo‘lmaydi.")
    previous, status = lead.status, status or lead.status
    if (note, status) == (lead.note, previous):
        return lead
    lead.note, lead.status = note, status
    lead.revision += 1
    if status != previous and lead.contacted_at is None and status != Status.SPAM:
        lead.contacted_at = timezone.now()
    lead.save(update_fields=["note", "status", "revision", "contacted_at", "updated_at"])
    if status != previous:
        record_audit_event(action="home_lead.status", request=request, actor=actor, target=lead,
                           before={"status": previous}, after={"status": status})
    return lead


@transaction.atomic
def delete(actor, *, public_id, revision, request=None):
    """Shaxsiy ma'lumotni butunlay o'chirish — faqat platforma egasi. Auditda ism va raqam qolmaydi."""
    if not (has_capability(actor, LEARNER_PII_VIEW) and actor.is_superuser):
        raise PermissionDenied
    lead = _locked(actor, public_id, revision)
    record_audit_event(action="home_lead.delete", request=request, actor=actor, target=lead,
                       before={"status": lead.status})
    Notification.objects.filter(external_key=f"home-lead-{lead.public_id}").delete()
    lead.delete()
