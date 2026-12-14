"""Owner-only mutation of the Telegram Mini App policy."""

from django.contrib.auth.hashers import check_password
from django.db import IntegrityError, transaction
from django.utils.crypto import constant_time_compare, salted_hmac

from users.auth_abuse import password_change_blocked, record_password_change_failure

from .access import is_control_center_owner
from .audit import record_audit_event
from .models import OperationalSettings
from .runtime_settings_forms import MiniAppSettingsForm


def _version(row):
    return salted_hmac("azurelms.miniapp.policy", str(row.updated_at), algorithm="sha256").hexdigest()


def miniapp_settings_form(request, row, *, submitted):
    if not submitted:
        return MiniAppSettingsForm(instance=row, initial={"expected_version": _version(row)}), 200

    try:
        with transaction.atomic():
            row = OperationalSettings.objects.select_for_update().filter(pk=1).first() or OperationalSettings()
            expected = _version(row)
            form = MiniAppSettingsForm(request.POST, instance=row)
            if not form.is_valid():
                return form, 400
            if not constant_time_compare(form.cleaned_data["expected_version"], expected):
                form.add_error(None, "Sozlamalar o‘zgargan. Sahifani yangilang.")
                return form, 409
            if not is_control_center_owner(request.user):
                return form, 403
            if password_change_blocked(request.user).allowed is False:
                form.add_error(None, "Juda ko‘p urinish bo‘ldi. Keyinroq qayta urinib ko‘ring.")
                return form, 429
            if not check_password(form.cleaned_data["owner_password"], request.user.password):
                record_password_change_failure(request.user)
                form.add_error("owner_password", "Joriy parol mos kelmadi.")
                return form, 400
            if form.settings_changed:
                before, after = form.changed_values()
                obj = form.save(commit=False)
                obj.updated_by = request.user
                if obj._state.adding:
                    obj.save(force_insert=True)
                else:
                    obj.save(update_fields=[*after, "updated_by", "updated_at"])
                record_audit_event(
                    action="settings.miniapp.update", request=request, target=obj,
                    target_label="Telegram Mini App", reason=form.cleaned_data["change_reason"],
                    before=before, after=after,
                )
            return form, 302
    except IntegrityError:
        fresh = OperationalSettings.objects.filter(pk=1).first() or OperationalSettings()
        form = MiniAppSettingsForm(request.POST, instance=fresh)
        form.add_error(None, "Sozlamalar o‘zgargan. Sahifani yangilang.")
        return form, 409
