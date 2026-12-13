"""Confirm and record owner changes to AI usage policy."""
from dataclasses import dataclass
from hashlib import sha256
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.core import signing
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from cohorts.models import Cohort
from core.access import is_control_center_owner
from core.audit import record_audit_event
from subscriptions.models import Plan

from .control_forms import AdvancedSettingsForm, GlobalLimitsForm, PlanPolicyForm, UsageEventForm
from .models import AIPlanPolicy, AISettings, AIUsageResetEvent, SystemAuditEvent
from .service import WINDOW_WEEK, _scope_users, apply_reset_event


FORMS = {
    "save_settings": GlobalLimitsForm,
    "save_advanced": AdvancedSettingsForm,
    "save_policy": PlanPolicyForm,
    "apply_event": UsageEventForm,
}
ACTIONS = {
    "save_settings": "ai.limits.update",
    "save_advanced": "ai.settings.update",
    "save_policy": "ai.plan_policy.update",
}
EXPIRED = "Bu tasdiq eskirgan. Sahifani yangilab, o‘zgarishni qayta tekshiring."
NO_CHANGES = "Qiymatlar o‘zgarmadi."
MAX_AGE = 30 * 60


class ChangeConflict(ValidationError):
    pass


@dataclass(frozen=True)
class Preview:
    approval: str
    title: str
    changes: tuple
    reason: str


def _require_owner(actor):
    if not is_control_center_owner(actor) or not get_user_model().objects.filter(
        pk=actor.pk, is_active=True, is_superuser=True,
    ).exists():
        raise PermissionDenied


def _fields(command):
    return [
        name for name in FORMS[command].base_fields
        if name not in ("revision", "change_reason")
    ]


def _limits_for_new_plan(settings):
    return {
        "token_limit_5h": settings.default_5h_token_limit,
        "token_limit_weekly": settings.default_weekly_token_limit,
        "is_active": False,
    }


def initial_values(command, settings, policy=None):
    if command == "apply_event":
        return {}
    if command == "save_policy" and policy is None:
        return _limits_for_new_plan(settings)
    obj = policy if command == "save_policy" else settings
    return {name: getattr(obj, name) for name in _fields(command)}


def _version(obj, values):
    return {"id": obj.pk, "values": values, "updated": obj.updated_at.isoformat() if obj.updated_at else None}


def _current(command, settings, plan=None, *, lock=False):
    policy = None
    if command == "save_policy":
        plans = Plan.objects.select_for_update() if lock else Plan.objects
        plan_obj = plans.filter(pk=plan).first()
        if plan_obj is None:
            raise ChangeConflict("Tarif topilmadi. Sahifani yangilang.")
        policies = AIPlanPolicy.objects.select_for_update() if lock else AIPlanPolicy.objects
        policy = policies.filter(plan_id=plan).first()
        return plan_obj, policy, _version(
            policy or AIPlanPolicy(), initial_values(command, settings, policy),
        )
    return None, None, _version(settings, initial_values(command, settings))


def make_revision(actor, command, *, settings, plan=None, policy=None):
    obj = (policy or AIPlanPolicy()) if command == "save_policy" else settings
    return signing.dumps({
        "actor": actor.pk, "command": command, "plan": plan, "nonce": uuid4().hex,
        "version": _version(obj, initial_values(command, settings, policy)),
    }, salt="ai-control.edit", compress=True)


def _load(token, salt, actor):
    try:
        payload = signing.loads(token, salt=salt, max_age=MAX_AGE)
    except signing.BadSignature as exc:
        raise ChangeConflict(EXPIRED) from exc
    if payload["actor"] != actor.pk:
        raise ChangeConflict(EXPIRED)
    return payload


def _event_state(values, *, lock=False):
    event = AIUsageResetEvent(**values)
    selection = ("cohort", Cohort) if event.cohort_id else ("plan", Plan)
    field, model = selection
    target_id = getattr(event, f"{field}_id")
    target_name = "Barcha mos foydalanuvchilar"
    if target_id:
        targets = model.objects.select_for_update() if lock else model.objects
        target = targets.filter(pk=target_id).first()
        if target is None:
            raise ChangeConflict("Tanlangan guruh yoki tarif endi mavjud emas.")
        target_name = target.name

    user_ids = list(_scope_users(event, active_since=timezone.now() - WINDOW_WEEK)
                    .order_by("pk").values_list("pk", flat=True))
    digest = sha256()
    for user_id in user_ids:
        digest.update(f"{user_id},".encode("ascii"))
    audience = {
        "count": len(user_ids), "members": digest.hexdigest(),
        "target_name": target_name,
        "latest_event": AIUsageResetEvent.objects.order_by("-pk").values_list("pk", flat=True).first(),
    }
    return event, audience, user_ids


def _display(value):
    if value is True:
        return "Ha"
    if value is False:
        return "Yo‘q"
    return "—" if value in ("", None) else value


def prepare_change(*, actor, command, cleaned, plan=None):
    _require_owner(actor)
    revision = _load(cleaned["revision"], "ai-control.edit", actor)
    if revision["command"] != command or revision["plan"] != plan:
        raise ChangeConflict(EXPIRED)
    reason = cleaned["change_reason"]
    values = {name: cleaned[name] for name in _fields(command) if name in cleaned}
    settings = AISettings.current()
    target, _, current = _current(command, settings, plan)
    if revision["version"] != current:
        raise ChangeConflict(EXPIRED)

    if command == "apply_event":
        event, audience, _ = _event_state(values)
        if not audience["count"]:
            raise ValidationError("Bu qamrovda amal ta’sir qiladigan foydalanuvchi yo‘q.")
        title = "Bonus berishni tasdiqlash" if event.kind == event.KIND_BONUS else "Hisobni yangilashni tasdiqlash"
        changes = (
            ("Qamrov", "—", audience["target_name"]),
            ("Davr", "—", event.get_window_display()),
            ("Foydalanuvchilar soni", "—", audience["count"]),
        )
        if event.kind == event.KIND_BONUS:
            changes += (("Har bir foydalanuvchiga bonus token", "—", event.bonus_tokens),)
    else:
        audience = None
        before = current["values"]
        form_labels = FORMS[command].base_fields
        changes = tuple(
            (form_labels[name].label, _display(before[name]), _display(value))
            for name, value in values.items() if before[name] != value
        )
        if not changes:
            raise ValidationError(NO_CHANGES)
        title = f"{target.name} tarifi uchun limitlar" if target else "AI sozlamalari o‘zgarishi"

    approval = signing.dumps({
        **revision, "reason": reason, "values": values, "audience": audience,
    }, salt="ai-control.approve", compress=True)
    return Preview(approval, title, changes, reason)


@transaction.atomic
def confirm_change(*, request, approval, confirmed):
    actor = request.user
    _require_owner(actor)
    if confirmed is not True:
        raise ValidationError("Amalni bajarish uchun o‘zgarishni tasdiqlang.")
    change = _load(approval, "ai-control.approve", actor)
    command = change["command"]
    action = ACTIONS.get(command)
    if command == "apply_event":
        action = f"ai.usage.{change['values']['kind']}"
    key = f"ai-control:{change['nonce']}"

    # All owner writes share this lock, including the first write to a cold database.
    # No validation failure or empty change provisions the row because the transaction rolls back.
    settings, created = AISettings.objects.select_for_update().get_or_create(singleton=True)
    _require_owner(actor)
    if SystemAuditEvent.objects.filter(actor=actor, idempotency_key=key).exists():
        raise ChangeConflict("Bu amal oldin bajarilgan. Yangidan yuborish uchun sahifani yangilang.")
    current_settings = AISettings() if created else settings
    target, policy, current = _current(command, current_settings, change["plan"], lock=True)
    if change["version"] != current:
        raise ChangeConflict(EXPIRED)

    values = change["values"]
    reason = change["reason"]
    before = current["values"]
    if command == "apply_event":
        event, audience, user_ids = _event_state(values, lock=True)
        if audience != change["audience"] or not user_ids:
            raise ChangeConflict("Qamrov yoki amallar tarixi o‘zgardi. Amalni qayta tekshiring.")
        event.reason = reason
        event.created_by = actor
        event.save()
        count = apply_reset_event(event, user_ids=user_ids)
        if count != len(user_ids):
            raise ChangeConflict("Foydalanuvchilar ro‘yxati o‘zgardi. Amalni qayta tekshiring.")
        target = event
        before = {"applied": False, "affected_count": 0}
        after = {**values, "affected_count": count, "applied": True, "target_name": audience["target_name"]}
        message = f"Amal {count} foydalanuvchiga qo‘llandi."
    else:
        after = {**before, **values}
        if before == after:
            raise ValidationError(NO_CHANGES)
        if command == "save_policy":
            policy = policy or AIPlanPolicy(plan=target)
            for name, value in values.items():
                setattr(policy, name, value)
            policy.save()
            target = policy
        else:
            for name, value in values.items():
                setattr(settings, name, value)
            settings.updated_by = actor
            settings.save(update_fields=[*values, "updated_by", "updated_at"])
            target = settings
        message = "O‘zgarishlar saqlandi."

    record_audit_event(
        action=action, request=request, actor=actor, target=target,
        reason=reason, before=before, after=after, idempotency_key=key,
    )
    return message
