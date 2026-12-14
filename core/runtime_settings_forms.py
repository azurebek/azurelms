"""Operatsion sozlamalar formalari — auditlangan mutation yuzasi (T0).

Brend, landing va kill-switch muharrirlaridagi bir xil patterni: majburiy
sabab, majburiy tasdiqlash va o'zgarish bo'lmasa hech narsa yozmaydigan no-op
yo'l.

**Nega Django admin yetarli emas.** `AISettingsAdmin` faqat `updated_by` ni
yozadi — sabab, tasdiq va `SystemAuditEvent` yo'q (PR #103 dagi Codex review
aynan shuni ko'rsatdi). Ya'ni admin orqali tahrirlash operatsion o'zgarishni
**izsiz** qoldiradi. Shu sabab bu ikki sozlama admin'da faqat **o'qish uchun**
ko'rinadi, yozish esa shu yerdan — sabab va audit bilan — boradi.

**Nega label va birlik alohida.** Modeldagi `verbose_name` da birlik qavs ichida
turadi (`"Lease muddati (soniya)"`) — admin ro'yxati uchun to'g'ri, chunki u
yerda ustun sarlavhasidan boshqa joy yo'q. Formada esa birlik maydonning
**ichida** suffiks bo'lib chiqadi: shunda label qisqa qoladi va qiymat qaysi
o'lchovda ekani aynan yozayotgan joyda ko'rinadi. Shu sabab formalar o'z
labellarini va `UNITS` ini beradi.
"""

from django import forms

from bot.models import BotRuntimeSettings
from core.models import OperationalSettings
from library.models import LibrarySettings
from users.models import ReminderSettings

REASON_HELP = (
    "Audit tarixida saqlanadi. Masalan: jonli darsda 429 ko'rindi, oraliq oshirildi."
)

#: Raqam maydonlari uchun umumiy widget sinflari. `brand-input` — backoffice'ning
#: mavjud input uslubi (ramka, radius, fokus halqasi); `--num` esa raqamga xos
#: qism: brauzerning o'z strelkalari o'chiriladi va kenglik cheklanadi, chunki
#: to'rt xonali son to'liq kenglikdagi maydonda tasodifiy ko'rinadi.
NUMBER_WIDGET_CLASS = "brand-input brand-input--num"


class _AuditedSettingsForm(forms.ModelForm):
    """Sabab + tasdiq majburiy bo'lgan umumiy asos."""

    #: `{maydon: birlik}` — maydon ichidagi suffiks uchun.
    UNITS: dict = {}

    change_reason = forms.CharField(
        label="O'zgartirish sababi",
        max_length=240,
        help_text=REASON_HELP,
        widget=forms.Textarea(attrs={"rows": 3, "class": "brand-input"}),
    )
    confirm_change = forms.BooleanField(
        label="O'zgartirishni tasdiqlayman",
        required=True,
    )

    #: Raqam bo'lmagan maydonlar — ularga `--num` uslubi (strelkasiz, tor,
    #: monospace) qo'yilmaydi, chunki ichida vergulli ro'yxat turadi.
    TEXT_FIELDS: tuple = ()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in self.Meta.fields:
            css = "brand-input" if name in self.TEXT_FIELDS else NUMBER_WIDGET_CLASS
            attrs = {"class": css}
            if name not in self.TEXT_FIELDS:
                attrs["inputmode"] = "numeric"
            self.fields[name].widget.attrs.update(attrs)

    def numeric_fields(self):
        """`(bound_field, birlik)` juftliklari — shablon shu ustidan yuradi.

        Django shablonida `{{ UNITS|get:field.name }}` qilib bo'lmaydi (dictdan
        o'zgaruvchi kalit bilan olish uchun filtr kerak), shuning uchun juftlik
        shu yerda tayyorlanadi.
        """
        for name in self.Meta.fields:
            yield self[name], self.UNITS.get(name, "")

    @property
    def settings_changed(self):
        """Sozlama maydonlaridan birortasi o'zgardimi.

        `change_reason` va `confirm_change` hisobga olinmaydi: ular har POST'da
        "o'zgargan" bo'lib ko'rinadi, ya'ni ularni qo'shib hisoblash no-op
        yo'lini butunlay ishlamas qilardi.
        """
        tracked = set(self.Meta.fields)
        return bool(tracked.intersection(self.changed_data))

    def changed_values(self):
        """`(before, after)` — audit yozuvi uchun, faqat o'zgargan maydonlar."""
        before, after = {}, {}
        for name in self.Meta.fields:
            if name not in self.changed_data:
                continue
            before[name] = self.initial.get(name)
            after[name] = self.cleaned_data.get(name)
        return before, after


class MiniAppSettingsForm(_AuditedSettingsForm):
    expected_version = forms.CharField(widget=forms.HiddenInput, max_length=64)
    owner_password = forms.CharField(
        label="Joriy parolingiz", strip=False, widget=forms.PasswordInput(attrs={"class": "brand-input", "autocomplete": "current-password"}),
    )

    class Meta:
        model = OperationalSettings
        fields = (
            "miniapp_init_ttl_seconds", "miniapp_future_skew_seconds", "miniapp_account_rate_per_minute",
            "miniapp_absolute_seconds", "miniapp_idle_seconds",
        )

    UNITS = {
        "miniapp_init_ttl_seconds": "soniya",
        "miniapp_future_skew_seconds": "soniya",
        "miniapp_account_rate_per_minute": "daqiqa ichida",
        "miniapp_absolute_seconds": "soniya",
        "miniapp_idle_seconds": "soniya",
    }

    def clean(self):
        from types import SimpleNamespace

        from bot.miniapp_security import policy_values

        cleaned = super().clean()
        if all(field in cleaned for field in self.Meta.fields):
            values = policy_values(SimpleNamespace(**cleaned), normalize=False)
            if values["miniapp_idle_seconds"] >= values["miniapp_absolute_seconds"]:
                self.add_error("miniapp_idle_seconds", "Bu muddat sessiyaning eng uzoq muddatidan kichik bo‘lishi kerak.")
        return cleaned


class BotDeliverySettingsForm(_AuditedSettingsForm):
    """Telegram yetkazish tezligi va qayta urinish siyosati."""

    UNITS = {
        "dm_batch_size": "xabar",
        "group_batch_size": "xabar",
        "poll_interval_seconds": "soniya",
        "lease_seconds": "soniya",
        "send_interval_ms": "ms",
        "max_attempts": "urinish",
        "base_backoff_seconds": "soniya",
        "max_backoff_seconds": "soniya",
        "metrics_flush_seconds": "soniya",
        "metrics_window_seconds": "soniya",
        "dead_letter_replay_limit": "qator",
    }

    class Meta:
        model = BotRuntimeSettings
        fields = (
            "dm_batch_size",
            "group_batch_size",
            "poll_interval_seconds",
            "lease_seconds",
            "send_interval_ms",
            "max_attempts",
            "base_backoff_seconds",
            "max_backoff_seconds",
            "metrics_flush_seconds",
            "metrics_window_seconds",
            "dead_letter_replay_limit",
        )
        labels = {
            "dm_batch_size": "DM navbati: bir siklda",
            "group_batch_size": "Guruh navbati: bir siklda",
            "poll_interval_seconds": "Sikllar orasidagi kutish",
            "lease_seconds": "Lease muddati",
            "send_interval_ms": "Yuborishlar orasidagi oraliq",
            "max_attempts": "Maksimal urinish soni",
            "base_backoff_seconds": "Birinchi kutish",
            "max_backoff_seconds": "Maksimal kutish",
            "metrics_flush_seconds": "Kuzatuv yozuvi oralig'i",
            "metrics_window_seconds": "O'lchov oynasi",
            "dead_letter_replay_limit": "Dead-letter: bir amalda",
        }


class ReminderSettingsForm(_AuditedSettingsForm):
    """Eslatma vaqtlari va jim soatlar (T2)."""

    TEXT_FIELDS = ("payment_days_before",)

    UNITS = {
        "payment_days_before": "kun",
        "teacher_review_after_days": "kundan keyin",
        "teacher_review_hour": "soat",
        "quiet_hours_start": "soat",
        "quiet_hours_end": "soat",
    }

    class Meta:
        model = ReminderSettings
        fields = (
            "payment_days_before",
            "teacher_review_after_days",
            "teacher_review_hour",
            "quiet_hours_start",
            "quiet_hours_end",
        )
        labels = {
            "payment_days_before": "To'lov eslatmasi: necha kun oldin",
            "teacher_review_after_days": "O'qituvchi eslatmasi",
            "teacher_review_hour": "O'qituvchi eslatmasi: yuborish soati",
            "quiet_hours_start": "Jim soatlar: boshlanishi",
            "quiet_hours_end": "Jim soatlar: tugashi",
        }


class OperationalThresholdsForm(_AuditedSettingsForm):
    """Control Center chiroqlarining chegaralari."""

    UNITS = {
        "backup_stale_after_days": "kundan keyin",
        "backup_retention_days": "kun",
        "queue_age_amber_minutes": "daqiqa",
        "queue_age_red_minutes": "daqiqa",
    }

    class Meta:
        model = OperationalSettings
        fields = (
            "backup_stale_after_days",
            "backup_retention_days",
            "queue_age_amber_minutes",
            "queue_age_red_minutes",
        )
        labels = {
            "backup_stale_after_days": "Zaxira eskirgan hisoblanadi",
            "backup_retention_days": "Zaxira saqlash muddati",
            "queue_age_amber_minutes": "Navbat yoshi: AMBER chegarasi",
            "queue_age_red_minutes": "Navbat yoshi: RED chegarasi",
        }


class DispatcherThresholdsForm(_AuditedSettingsForm):
    """Bot dispatcher chirog'ining chegaralari (T4).

    `OperationalThresholdsForm` bilan **bir modelda**, ammo alohida forma.
    Ikki sabab: sahifada to'qqizta raqam bitta panelda o'qilmas bo'lib
    qolardi, va audit yozuvi aniqroq bo'ladi — «navbat chegarasi» bilan
    «bot javob vaqti» bir xil amal nomi ostida ko'rinmaydi.

    ModelForm faqat o'z maydonlarini yozadi, shuning uchun bu formani saqlash
    navbat chegaralariga tegmaydi.
    """

    UNITS = {
        "dispatcher_stale_after_seconds": "soniya",
        "dispatcher_dead_after_seconds": "soniya",
        "handler_latency_amber_ms": "ms",
        "handler_latency_red_ms": "ms",
        "handler_error_amber_percent": "%",
        "handler_error_red_percent": "%",
    }

    class Meta:
        model = OperationalSettings
        fields = (
            "dispatcher_stale_after_seconds",
            "dispatcher_dead_after_seconds",
            "handler_latency_amber_ms",
            "handler_latency_red_ms",
            "handler_error_amber_percent",
            "handler_error_red_percent",
        )
        labels = {
            "dispatcher_stale_after_seconds": "Bot belgisi: AMBER chegarasi",
            "dispatcher_dead_after_seconds": "Bot belgisi: RED chegarasi",
            "handler_latency_amber_ms": "Javob vaqti: AMBER chegarasi",
            "handler_latency_red_ms": "Javob vaqti: RED chegarasi",
            "handler_error_amber_percent": "Xato foizi: AMBER chegarasi",
            "handler_error_red_percent": "Xato foizi: RED chegarasi",
        }


class ExamReceiptSettingsForm(_AuditedSettingsForm):
    UNITS = {"exam_receipt_limit": "yozuv"}

    class Meta:
        model = OperationalSettings
        fields = ("exam_receipt_limit",)
        labels = {"exam_receipt_limit": "Texnik tasdiqlar sig‘imi"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs['id'] = f'id_exam_receipts_{name}'


class CheckoutSettingsForm(_AuditedSettingsForm):
    UNITS = {"checkout_quote_minutes": "daqiqa"}

    class Meta:
        model = OperationalSettings
        fields = ("checkout_quote_minutes",)
        labels = {"checkout_quote_minutes": "Summa tasdig‘i muddati"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs['id'] = f'id_checkout_{name}'


class PublicIntentSettingsForm(_AuditedSettingsForm):
    """Kurs sahifasidan boshlangan xarid niyati havolasi muddati (PUB1.3d)."""

    UNITS = {"public_intent_minutes": "daqiqa"}

    class Meta:
        model = OperationalSettings
        fields = ("public_intent_minutes",)
        labels = {"public_intent_minutes": "Kursga qaytish havolasi muddati"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs['id'] = f'id_public_intent_{name}'


class MaintenanceSettingsForm(_AuditedSettingsForm):
    """Texnik ishlar sahifasining `Retry-After` vaqti (PUB1.7a). 0 — vaqt aytilmaydi."""

    UNITS = {"maintenance_retry_after_minutes": "daqiqa"}

    class Meta:
        model = OperationalSettings
        fields = ("maintenance_retry_after_minutes",)
        labels = {"maintenance_retry_after_minutes": "Qayta urinish vaqti"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs['id'] = f'id_maintenance_{name}'


class AuthThrottleSettingsForm(_AuditedSettingsForm):
    """Login, ro'yxat, parol tiklash va Telegram kirishi urinishlari (PUB1.0c).

    Yoqish/o'chirish bu formada emas — `auth_throttle_enforcement` flagida.
    Bitta narsani ikki joy boshqarsa owner qaysi biri amalda ekanini bilmay
    qoladi.
    """

    UNITS = {
        "auth_login_account_limit": "urinish",
        "auth_login_ip_limit": "urinish",
        "auth_login_window_minutes": "daqiqa",
        "auth_register_ip_limit": "hisob",
        "auth_register_attempt_ip_limit": "urinish",
        "auth_register_window_minutes": "daqiqa",
        "auth_reset_account_limit": "so‘rov",
        "auth_reset_ip_limit": "so‘rov",
        "auth_reset_window_minutes": "daqiqa",
        "auth_telegram_init_ip_limit": "urinish",
        "auth_telegram_init_window_minutes": "daqiqa",
        "certificate_verify_ip_limit": "so‘rov",
        "certificate_verify_window_minutes": "daqiqa",
        "auth_throttle_rows_amber": "qator",
    }

    class Meta:
        model = OperationalSettings
        fields = (
            "auth_login_account_limit",
            "auth_login_ip_limit",
            "auth_login_window_minutes",
            "auth_register_ip_limit",
            "auth_register_attempt_ip_limit",
            "auth_register_window_minutes",
            "auth_reset_account_limit",
            "auth_reset_ip_limit",
            "auth_reset_window_minutes",
            "auth_telegram_init_ip_limit",
            "auth_telegram_init_window_minutes",
            "certificate_verify_ip_limit",
            "certificate_verify_window_minutes",
            "auth_throttle_rows_amber",
        )
        labels = {
            "auth_login_account_limit": "Login: bitta hisobga xato urinish",
            "auth_login_ip_limit": "Login: bitta manzildan xato urinish",
            "auth_login_window_minutes": "Login oynasi",
            "auth_register_ip_limit": "Ro‘yxat: bitta manzildan yangi hisob",
            "auth_register_attempt_ip_limit": "Ro‘yxat: bitta manzildan xato urinish",
            "auth_register_window_minutes": "Ro‘yxat oynasi",
            "auth_reset_account_limit": "Parol tiklash: bitta email uchun",
            "auth_reset_ip_limit": "Parol tiklash: bitta manzildan",
            "auth_reset_window_minutes": "Parol tiklash oynasi",
            "auth_telegram_init_ip_limit": "Telegram kirishi: bitta manzildan",
            "auth_telegram_init_window_minutes": "Telegram kirishi oynasi",
            "certificate_verify_ip_limit": "Sertifikat tekshiruvi: noto‘g‘ri kod",
            "certificate_verify_window_minutes": "Sertifikat tekshiruvi oynasi",
            "auth_throttle_rows_amber": "Hisoblagich jadvali ogohlantirishi",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs['id'] = f'id_auth_throttle_{name}'


class MaterialLibrarySettingsForm(_AuditedSettingsForm):
    """Material kutubxonasining fayl hajmi chegarasi.

    Ruxsat etilgan fayl **turlari** bu yerda yo'q: turlar allowlisti
    xavfsizlik qarori va `core/upload_validation.py` da qoladi. Sozlamaga
    faqat operatsion qiymat — hajm chiqariladi.
    """

    UNITS = {"max_upload_mb": "MB"}

    class Meta:
        model = LibrarySettings
        fields = ("max_upload_mb",)
        labels = {"max_upload_mb": "Material fayli uchun hajm chegarasi"}
