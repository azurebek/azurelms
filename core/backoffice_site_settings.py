"""Owner settings for the public contact channels and transfer destination."""
import json
import re

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils.crypto import constant_time_compare, salted_hmac
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from core.access import is_control_center_owner
from core.audit import audit_trail_for_action, record_audit_event
from frontend.models import SiteSettings
from frontend.payment_details import configured_payment, normalized_card

FIELDS = ("contact_phone", "contact_email", "payment_card_number", "payment_card_holder",
          "payment_provider_label", "payment_instruction")


def revision(site, user):
    payload = json.dumps([user.pk, *(getattr(site, name) for name in FIELDS)])
    return salted_hmac("public-site-settings", payload, algorithm="sha256").hexdigest()


class SiteContactsPaymentForm(forms.ModelForm):
    revision = forms.CharField(widget=forms.HiddenInput, max_length=64)
    reason = forms.CharField(label="O‘zgarish sababi", max_length=240, widget=forms.Textarea(attrs={"rows": 2}))
    confirm = forms.BooleanField(label="Aloqa va to‘lov ma’lumotlarini tekshirdim", required=True)

    class Meta:
        model = SiteSettings
        fields = FIELDS

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["contact_phone"].required = False
        self.fields["contact_email"].required = False
        self.initial.update(
            revision=revision(self.instance, user),
            contact_phone=self.instance.public_contact_phone,
            contact_email=self.instance.public_contact_email,
            payment_card_number=normalized_card(self.instance.payment_card_number),
        )
        self.fields["payment_card_number"].help_text = "16 raqam. Bo‘sh qoldirilsa karta ko‘rsatilmaydi."
        self.fields["reason"].help_text = "Sabab maydoniga karta raqamini yozmang."
        for field in self.visible_fields():
            if not isinstance(field.field.widget, forms.CheckboxInput):
                field.field.widget.attrs["class"] = "lc-input"

    def clean_contact_phone(self):
        value = self.cleaned_data["contact_phone"]
        if value:
            digits = re.sub(r"[\s()-]", "", value)
            if not re.fullmatch(r"\+?[0-9]{7,15}", digits) or digits.lstrip("+") == "998901234567":
                raise forms.ValidationError("Haqiqiy aloqa telefonini kiriting yoki maydonni bo‘sh qoldiring.")
        return value

    def clean_contact_email(self):
        value = self.cleaned_data["contact_email"]
        if value.lower() == SiteSettings.PLACEHOLDER_CONTACT["contact_email"]:
            raise forms.ValidationError("Namuna emailni almashtiring yoki maydonni bo‘sh qoldiring.")
        return value

    def clean_payment_card_number(self):
        value = self.cleaned_data["payment_card_number"]
        number = normalized_card(value)
        if value and not number:
            raise forms.ValidationError("Namuna o‘rniga 16 raqamli to‘lov kartasini kiriting.")
        return number

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("payment_card_number") and not cleaned.get("payment_card_holder"):
            self.add_error("payment_card_holder", "Karta egasini kiriting.")
        return cleaned


class StaleSettings(Exception):
    pass


@transaction.atomic
def save_site_contacts_payment(request, form):
    from django.core.exceptions import PermissionDenied

    if not is_control_center_owner(request.user):
        raise PermissionDenied
    site = SiteSettings.objects.select_for_update().filter(pk=1).first() or SiteSettings(pk=1)
    if not constant_time_compare(form.cleaned_data["revision"], revision(site, request.user)):
        raise StaleSettings
    values = {f: form.cleaned_data[f] for f in FIELDS if getattr(site, f) != form.cleaned_data[f]}
    if not values:
        return False
    for field, value in values.items():
        setattr(site, field, value)
    if site._state.adding:
        site.save(force_insert=True)
    else:
        site.save(update_fields=values.keys())
    # Values may contain a PAN, contact address or recipient name.
    reason = re.sub(r"(?<![0-9])(?:[0-9][\s-]?){15}[0-9](?![0-9])", "[yashirildi]", form.cleaned_data["reason"])
    record_audit_event(action="site.contacts_payment.update", request=request, target=site,
                       target_label="Sayt sozlamalari", reason=reason,
                       after={"changed_fields": ", ".join(values), "payment_configured": bool(configured_payment(site))})
    return True


@login_required
@user_passes_test(is_control_center_owner)
@require_http_methods(["GET", "POST"])
@never_cache
def site_settings(request):
    site = SiteSettings.current()
    ready = configured_payment(site)
    form = SiteContactsPaymentForm(request.POST if request.method == "POST" else None,
                                   instance=site, user=request.user)
    status = 200
    if request.method == "POST":
        if form.is_valid():
            try:
                changed = save_site_contacts_payment(request, form)
            except StaleSettings:
                form.add_error(None, "Sozlamalar boshqa oynada o‘zgargan. Sahifani yangilab, qayta tekshiring.")
                status = 409
            else:
                if changed:
                    messages.success(request, "Sayt sozlamalari yangilandi.")
                else:
                    messages.info(request, "Saqlanadigan o‘zgarish yo‘q.")
                return redirect("backoffice_site_settings")
        else:
            status = 400
    return render(request, "backoffice/site_settings.html", {
        "active_nav": "backoffice", "bo_active": "design", "counts": {}, "form": form,
        "payment_ready": ready, "changes": audit_trail_for_action("site.contacts_payment.update"),
    }, status=status)
