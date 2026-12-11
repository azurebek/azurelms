"""Validated owner inputs for changing AI usage policy."""
from django import forms

from aicontrol.models import AIUsageResetEvent, MAX_TOKEN_COUNT
from cohorts.models import Cohort
from subscriptions.models import Plan


def number(label, *, minimum=0, help_text=""):
    return forms.IntegerField(
        label=label, min_value=minimum, max_value=MAX_TOKEN_COUNT, help_text=help_text,
    )


class ChangeForm(forms.Form):
    revision = forms.CharField(max_length=2048, widget=forms.HiddenInput)
    change_reason = forms.CharField(label="O‘zgarish sababi", max_length=200)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.visible_fields():
            if not isinstance(field.field.widget, forms.CheckboxInput):
                field.field.widget.attrs["class"] = "field-input"
        reason = self.fields.pop("change_reason")
        self.fields["change_reason"] = reason


class LimitsForm(ChangeForm):
    short_limit = ""
    long_limit = ""

    def clean(self):
        data = super().clean()
        if (
            self.short_limit in data and self.long_limit in data
            and data[self.long_limit] < data[self.short_limit]
        ):
            self.add_error(self.long_limit, "Haftalik limit 5 soatlik limitdan kichik bo‘lmasligi kerak.")
        return data


class GlobalLimitsForm(LimitsForm):
    short_limit = "default_5h_token_limit"
    long_limit = "default_weekly_token_limit"

    enforcement_enabled = forms.BooleanField(required=False, label="AI foydalanish limitlari amal qiladi")
    exempt_staff = forms.BooleanField(required=False, label="Xodimlarga limit qo‘llanmaydi")
    default_5h_token_limit = number("5 soatlik umumiy limit", help_text="0 qiymati AI foydalanishini shu davrda cheklaydi.")
    default_weekly_token_limit = number("Haftalik umumiy limit")


class AdvancedSettingsForm(ChangeForm):
    default_model = forms.CharField(required=False, max_length=80, label="Saqlangan standart model")
    default_effort = forms.CharField(required=False, max_length=20, label="Saqlangan qidiruv darajasi")
    supply_enforcement_enabled = forms.BooleanField(required=False, label="Provayder so‘rovlariga umumiy budjet qo‘llanadi")
    supply_daily_request_limit = number("Kunlik provayder so‘rovlari limiti")
    supply_minute_request_limit = number("Bir daqiqalik provayder so‘rovlari limiti")
    supply_daily_token_limit = number("Kunlik provayder tokenlari limiti")
    supply_default_reservation_tokens = number("Bir so‘rov uchun token zaxirasi")
    supply_cooldown_seconds = number("Kvota xatosidan keyingi tanaffus (soniya)")
    guest_demo_enabled = forms.BooleanField(required=False, label="Telegram mehmon sinovi yoqilgan")
    heavy_search_enabled = forms.BooleanField(required=False, label="Kengaytirilgan qidiruv yoqilgan")

    def clean(self):
        data = super().clean()
        # An empty input may explicitly clear a value. An omitted input may not.
        for name in ("default_model", "default_effort"):
            if self.add_prefix(name) not in self.data:
                data.pop(name, None)
        return data


class PlanPolicyForm(LimitsForm):
    short_limit = "token_limit_5h"
    long_limit = "token_limit_weekly"

    token_limit_5h = number("5 soatlik tarif limiti")
    token_limit_weekly = number("Haftalik tarif limiti")
    is_active = forms.BooleanField(required=False, label="Bu tarif uchun alohida limit amal qiladi")


class UsageEventForm(ChangeForm):
    scope = forms.ChoiceField(
        label="Kimga", choices=(("", "Qamrovni tanlang"), *AIUsageResetEvent.SCOPE_CHOICES),
    )
    cohort_id = forms.ModelChoiceField(
        label="Guruh", required=False, queryset=Cohort.objects.select_related("course").order_by("name", "pk"),
    )
    plan_id = forms.ModelChoiceField(label="Tarif", required=False, queryset=Plan.objects.order_by("order", "pk"))
    kind = forms.ChoiceField(
        label="Amal", choices=(("", "Amalni tanlang"), ("reset", "Foydalanish hisobini yangilash"), ("bonus", "Bonus berish")),
    )
    window = forms.ChoiceField(label="Davr", choices=(("", "Davrni tanlang"), *AIUsageResetEvent.WINDOW_CHOICES))
    bonus_tokens = forms.IntegerField(
        label="Har bir foydalanuvchiga bonus token", required=False, min_value=0, max_value=MAX_TOKEN_COUNT,
    )

    def clean(self):
        data = super().clean()
        scope = data.get("scope")
        if scope:
            for target, name in (("cohort", "cohort_id"), ("plan", "plan_id")):
                if name not in data:
                    continue
                if scope == target and data[name] is None:
                    self.add_error(name, "Kerakli qamrovni tanlang.")
                elif scope != target and data[name] is not None:
                    self.add_error(name, "Bu maydon tanlangan qamrovga tegishli emas.")
                if data.get(name) is not None:
                    data[name] = data[name].pk
        if "bonus_tokens" in data:
            if data.get("kind") == "bonus" and not data["bonus_tokens"]:
                self.add_error("bonus_tokens", "Bonus miqdori 0 dan katta bo‘lishi kerak.")
            elif data.get("kind") == "reset" and data["bonus_tokens"]:
                self.add_error("bonus_tokens", "Hisob yangilashda bonus miqdorini bo‘sh qoldiring.")
            else:
                data["bonus_tokens"] = data["bonus_tokens"] or 0
        return data


class ConfirmAIChangeForm(forms.Form):
    approval = forms.CharField(max_length=4096, widget=forms.HiddenInput)
    confirmed = forms.BooleanField(label="Ko‘rsatilgan o‘zgarishni tasdiqlayman")
