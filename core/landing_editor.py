"""Owner's audited landing editor and read-only renderer previews."""
from copy import copy

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from core.access import is_control_center_owner
from core.audit import audit_trail_for
from core.backoffice_navigation import CALM_FLAG, flags
from core.frontend_v1 import calm_template_names
from frontend.models import LandingRevision
from frontend.public_content import classic_home_renderer, home_projection
from frontend.public_v1 import render_public
from .landing_changes import (
    STEP_FIELDS, current_state, ordered_steps, preview_digest, preview_values, publish, snapshot, state_digest,
)
from .landing_forms import LandingPageForm, LandingStepsFormSet, RENDERERS, RestoreLandingForm


def _candidate(form, steps):
    rows = [dict(id=item.instance.pk, **{name: getattr(item.instance, name) for name in STEP_FIELDS})
            for item in steps.forms if item.instance.pk or item.has_changed()]
    return {"page": {name: form.cleaned_data[name] for name in form.Meta.fields}, "steps": ordered_steps(rows)}


def _preview(request, page, state, renderer):
    preview_page, preview_steps = preview_values(copy(page), state)
    context = home_projection(renderer, page=preview_page, steps=preview_steps)
    # Keep the public header and calls to action identical to a guest visit.
    # The editor renders the document inside an inert, scriptless frame.
    guest = copy(request)
    guest.user = AnonymousUser()
    return render_public(guest, "index.html", context, renderer=renderer).content.decode()


def _changes(before, after, form):
    def steps(state):
        return [row["title"] for row in state["steps"] if row["is_visible"]]
    fields = [(form.fields[key].label, value, after["page"][key])
              for key, value in before["page"].items() if value != after["page"][key]]
    if before["steps"] != after["steps"]:
        old = " → ".join(steps(before)) or "Amaldagi namunaviy qadamlar"
        new = " → ".join(steps(after)) or "Amaldagi namunaviy qadamlar"
        fields.append(("Jarayon qadamlari", old, new))
    return fields


@login_required
@user_passes_test(is_control_center_owner)
@require_http_methods(["GET", "POST"])
@never_cache
def landing(request):
    page, rows = current_state()
    before = snapshot(page, rows)
    base = state_digest(before, request.user)
    renderer = classic_home_renderer()
    post = request.POST if request.method == "POST" else None
    action = post.get("action", "") if post is not None else ""
    restoring = action in {"preview_rollback", "rollback"}
    form = LandingPageForm(post if not restoring else None, instance=copy(page),
                           applying=action == "publish",
                           initial={"base": base, "renderer": renderer})
    steps = LandingStepsFormSet(post if not restoring else None, prefix="steps")
    restore = None
    rollback_id = None
    candidate = None
    preview = None
    status = 200
    if restoring:
        restore = RestoreLandingForm(post, applying=action == "rollback")
        if restore.is_valid():
            revision = get_object_or_404(LandingRevision, pk=restore.cleaned_data["revision"], kind="content")
            rollback_id = revision.pk
            renderer = restore.cleaned_data["renderer"]
            candidate = revision.before
    elif action in {"preview", "publish"}:
        fields_ok = form.is_valid()
        steps_ok = steps.is_valid()
        if fields_ok and steps_ok:
            renderer = form.cleaned_data["renderer"]
            candidate = _candidate(form, steps)
            ids = [r["id"] for r in candidate["steps"] if r["id"]]
            if sorted(ids) != sorted(row.pk for row in rows):
                form.add_error(None, "Qadamlar o‘zgargan. Sahifani yangilab, yana urinib ko‘ring.")
                candidate = None
                status = 409
    if post is not None and candidate is None and status == 200:
        status = 400
    if candidate is not None:
        decision = restore if restoring else form
        current_base = decision.cleaned_data["base"]
        confirmation = preview_digest(request.user, renderer, before, candidate, rollback_id=rollback_id)
        if current_base != base:
            decision.add_error(None, "Bosh sahifa o‘zgargan. Yangilangan sahifadan boshlang.")
            status = 409
        elif action in {"publish", "rollback"}:
            try:
                changed = publish(request, base=base, proposed=candidate, renderer=renderer,
                                  confirmation=decision.cleaned_data["preview_key"],
                                  reason=decision.cleaned_data["change_reason"], rollback_id=rollback_id)
            except ValidationError as error:
                decision.add_error(None, error)
                status = 409
            else:
                if changed:
                    messages.success(request, "Bosh sahifa saqlandi.")
                else:
                    messages.info(request, "Saqlanadigan o‘zgarish yo‘q.")
                return redirect("backoffice_landing")
        else:
            preview = {
                "document": _preview(request, page, candidate, renderer),
                "changes": _changes(before, candidate, form),
                "key": confirmation,
                "renderer": dict(RENDERERS)[renderer],
            }
    templates = calm_template_names("backoffice/landing_editor.html", enabled=flags(request)[CALM_FLAG])
    return render(request, templates, {
        "active_nav": "backoffice", "bo_active": "landing", "counts": {},
        "form": form, "steps": steps, "preview": preview, "restore": restore,
        "rollback_id": rollback_id, "base": base, "renderer": renderer,
        "recent_landing_changes": audit_trail_for(page),
        "revisions": LandingRevision.objects.filter(kind="content").order_by("-pk")[:12],
    }, status=status)
