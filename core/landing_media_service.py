"""Validated hero media and reversible references for the public landing."""
import hashlib
import json
from pathlib import Path
from uuid import uuid4

from django import forms
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils.crypto import constant_time_compare, salted_hmac

from core.access import is_control_center_owner
from core.audit import record_audit_event
from core.upload_validation import MB, PROFILES, validate_upload
from frontend.models import LandingPage, LandingRevision

MEDIA_FIELDS = ("hero_image", "hero_video")
FILE_EXTENSIONS = {"jpeg": "jpg", "png": "png", "webp": "webp", "gif": "gif", "mp4": "mp4", "webm": "webm"}
MAX_VIDEO_MB = PROFILES['video']['max_bytes'] // MB


def media_snapshot(page):
    return {name: getattr(page, name).name or "" for name in MEDIA_FIELDS}


def digest(actor, *parts):
    return salted_hmac("landing-hero-media", json.dumps([actor.pk, *parts], sort_keys=True),
                       algorithm="sha256").hexdigest()


class MediaForm(forms.Form):
    operation = forms.ChoiceField(label="Birinchi ekran", choices=(
        ("image", "Rasm yuklash"), ("video", "Video yuklash"), ("remove", "Rasm va videoni yashirish"),
        ("restore", "Oldingi rasm yoki videoni qaytarish"),
    ))
    upload = forms.FileField(label="Rasm yoki video", required=False,
                            widget=forms.FileInput(attrs={"accept": "image/png,image/jpeg,image/webp,image/gif,video/mp4,video/webm"}))
    previous = forms.IntegerField(label="Oldingi yozuv", min_value=1, required=False)
    base = forms.CharField(widget=forms.HiddenInput, max_length=64)
    preview_key = forms.CharField(widget=forms.HiddenInput, max_length=64, required=False)
    change_reason = forms.CharField(label="O‘zgarish sababi", max_length=240)
    confirm_change = forms.BooleanField(label="Jonli bosh sahifadagi mediani o‘zgartirishni tasdiqlayman")

    def __init__(self, *args, applying=False, revisions=(), **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("change_reason", "confirm_change"):
            self.fields[name].required = applying
        self.fields["previous"].widget = forms.Select(
            choices=[("", "Tanlang"), *((row.pk, f"{row.created_at:%d.%m.%Y %H:%M}") for row in revisions)],
        )

    def clean(self):
        cleaned = super().clean()
        operation, upload = cleaned.get("operation"), cleaned.get("upload")
        if operation in {"image", "video"}:
            if not upload:
                self.add_error("upload", "Avval faylni tanlang.")
                return cleaned
            try:
                if operation == "image":
                    kind = validate_upload(upload, profile="image")
                    forms.ImageField().clean(upload)
                else:
                    kind = validate_upload(upload, profile="video")
                    if Path(upload.name).suffix.lower() not in {".mp4", ".webm"}:
                        raise ValidationError("MP4 yoki WebM video tanlang.")
            except ValidationError as error:
                self.add_error("upload", error)
                return cleaned
            checksum = hashlib.sha256()
            for chunk in upload.chunks():
                checksum.update(chunk)
            upload.seek(0)
            cleaned["file_kind"] = kind
            cleaned["proposal"] = {"operation": operation, "sha256": checksum.hexdigest(), "kind": kind}
        elif operation == "restore":
            if upload:
                self.add_error("upload", "Oldingi faylni qaytarish uchun yuklama kerak emas.")
            prev = LandingRevision.objects.filter(pk=cleaned.get("previous"), kind="media").first()
            if not prev:
                self.add_error("previous", "Qaytariladigan yozuvni tanlang.")
            else:
                cleaned["proposal"] = {"operation": operation, "revision": prev.pk, "files": prev.before}
        elif operation == "remove":
            if upload:
                self.add_error("upload", "Mediani yashirish uchun tanlangan faylni olib tashlang.")
            cleaned["proposal"] = {"operation": operation}
        return cleaned


def _storage_field(field):
    return LandingPage._meta.get_field(field)


def save_media(request, cleaned):
    if not is_control_center_owner(request.user):
        raise PermissionDenied
    written = None
    proposal = cleaned["proposal"]
    try:
        with transaction.atomic():
            page = LandingPage.objects.select_for_update().filter(pk=1).first() or LandingPage(pk=1)
            old = media_snapshot(page)
            if not constant_time_compare(digest(request.user, old), cleaned["base"]):
                raise ValidationError("Bosh sahifa fayli o‘zgargan. Sahifani yangilang.")
            if not constant_time_compare(digest(request.user, old, proposal), cleaned["preview_key"]):
                raise ValidationError("Aynan shu faylni avval namunada tekshiring.")
            values = dict.fromkeys(MEDIA_FIELDS, "")
            if proposal["operation"] == "restore":
                values.update(proposal["files"])
                for name, path in values.items():
                    if path and not _storage_field(name).storage.exists(path):
                        raise ValidationError("Oldingi fayl saqlovchida topilmadi.")
            elif proposal["operation"] in {"image", "video"}:
                field = "hero_" + proposal["operation"]
                storage = _storage_field(field).storage
                extension = FILE_EXTENSIONS[cleaned["file_kind"]]
                suffix = f"{proposal['sha256']}.{extension}"
                other = "hero_video" if field == "hero_image" else "hero_image"
                if not old[other] and old[field].endswith(suffix) and storage.exists(old[field]):
                    return False
                path = storage.save(f"landing/hero/{uuid4().hex[:12]}-{suffix}", cleaned["upload"],
                                    max_length=_storage_field(field).max_length)
                written = (storage, path)
                values[field] = path
            if values == old:
                return False
            for name, path in values.items():
                setattr(page, name, path)
            if page._state.adding:
                page.save(force_insert=True)
            else:
                page.save(update_fields=MEDIA_FIELDS)
            revision = LandingRevision.objects.create(kind="media", before=old, after=values)
            record_audit_event(action="landing.media.update", request=request, target=page,
                               target_label="Bosh sahifa media", reason=cleaned["change_reason"],
                               after={"operation": proposal["operation"], "revision_id": revision.pk})
    except Exception:
        if written:
            # Only the newly generated, unpublished object belongs to this
            # failed transaction. Retain all prior references and files.
            storage, path = written
            storage.delete(path)
        raise
    return True
