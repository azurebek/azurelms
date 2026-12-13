"""Compare, preview and publish a landing snapshot without editing other sections."""
import json

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils.crypto import constant_time_compare, salted_hmac

from core.access import is_control_center_owner
from core.audit import record_audit_event
from frontend.models import LandingPage, LandingProcessStep, LandingRevision
from .landing_forms import _EDITABLE_FIELDS

STEP_FIELDS = ("title", "description", "icon_class", "color_class", "is_visible", "order")
PAGE_FIELDS = _EDITABLE_FIELDS


def snapshot(page, steps):
    return {
        "page": {name: getattr(page, name) for name in PAGE_FIELDS},
        "steps": [dict(id=step.pk, **{name: getattr(step, name) for name in STEP_FIELDS}) for step in steps],
    }


def current_state(page=None, *, lock=False):
    pages, steps = LandingPage.objects, LandingProcessStep.objects
    if lock:
        pages, steps = pages.select_for_update(), steps.select_for_update()
    if page is None:
        page = pages.filter(pk=1).first() or LandingPage(pk=1)
    return page, list(steps.order_by("order", "pk"))


def state_digest(state, user):
    return salted_hmac("landing-state", json.dumps([user.pk, state], sort_keys=True),
                       algorithm="sha256").hexdigest()


def preview_digest(user, renderer, before, after, *, rollback_id=None):
    return salted_hmac(
        "landing-preview", json.dumps([user.pk, renderer, rollback_id, before, after], sort_keys=True),
        algorithm="sha256",
    ).hexdigest()


def ordered_steps(steps):
    # A new row sorts after existing rows sharing its order. After insertion,
    # its database id gives it the same position.
    return sorted(steps, key=lambda step: (step["order"], step["id"] is None, step["id"] or 0))


def preview_values(page, state):
    for name, value in state["page"].items():
        setattr(page, name, value)
    return page, [LandingProcessStep(pk=row["id"], **{name: row[name] for name in STEP_FIELDS})
                  for row in ordered_steps(state["steps"])]


def apply_steps(current, proposed):
    incoming = {}
    for values in ordered_steps(proposed):
        pk = values["id"]
        data = {name: values[name] for name in STEP_FIELDS}
        previous = current.get(pk)
        if previous is None:
            if pk is None:
                step = LandingProcessStep.objects.create(**data)
            else:
                # A rollback may restore a previous row. Never edit a row
                # outside this singleton editor and its saved snapshots.
                step = LandingProcessStep.objects.create(pk=pk, **data)
        else:
            changed = [name for name in STEP_FIELDS if getattr(previous, name) != data[name]]
            for name in changed:
                setattr(previous, name, data[name])
            if changed:
                previous.save(update_fields=changed)
            step = previous
        incoming[step.pk] = step
    # Undoing the creation of a row removes only that landing step. No
    # unrelated content model or media file is removed.
    removed = current.keys() - incoming.keys()
    if removed:
        LandingProcessStep.objects.filter(pk__in=removed).delete()
    return sorted(incoming.values(), key=lambda step: (step.order, step.pk))


@transaction.atomic
def publish(request, *, base, proposed, renderer, confirmation, reason, rollback_id=None):
    if not is_control_center_owner(request.user):
        raise PermissionDenied
    page, steps = current_state(lock=True)
    before = snapshot(page, steps)
    if not constant_time_compare(state_digest(before, request.user), base):
        raise ValidationError("Bosh sahifa boshqa oynada o‘zgargan. Sahifani yangilang.")
    expected = preview_digest(request.user, renderer, before, proposed, rollback_id=rollback_id)
    if not constant_time_compare(confirmation, expected):
        raise ValidationError("Saqlashdan oldin shu o‘zgarishlarni namuna oynasida tekshiring.")
    if before == proposed:
        return False
    changed = [name for name in PAGE_FIELDS if before["page"][name] != proposed["page"][name]]
    for name in changed:
        setattr(page, name, proposed["page"][name])
    if page._state.adding:
        page.save(force_insert=True)
    elif changed:
        page.save(update_fields=changed)
    if before["steps"] != proposed["steps"]:
        steps = apply_steps({row.pk: row for row in steps}, proposed["steps"])
    saved = snapshot(page, steps)
    change = LandingRevision.objects.create(before=before, after=saved)
    record_audit_event(action="landing.rollback" if rollback_id else "landing.update",
                       request=request, target=page, target_label="Bosh sahifa", reason=reason,
                       after={"fields": ", ".join(changed), "steps_changed": before["steps"] != saved["steps"],
                              "revision_id": change.pk, "restored_revision": rollback_id})
    return True
