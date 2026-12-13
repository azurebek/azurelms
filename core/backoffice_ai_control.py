"""Backoffice adapter for the audited AI control service."""
from datetime import timedelta

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import Count, Sum
from django.shortcuts import redirect, render
from django.utils import timezone

from aicontrol.control_forms import ConfirmAIChangeForm
from aicontrol.control_service import (
    FORMS, NO_CHANGES, ChangeConflict, confirm_change, initial_values, make_revision, prepare_change,
)
from aicontrol.models import AIPlanPolicy, AISettings, AIUsageResetEvent, AIUserAllowance, SystemAuditEvent
from messenger.models import AIResponseRun
from subscriptions.models import Plan


def _form(command, actor, settings, *, data=None, plan_id=None, policy=None):
    initial = initial_values(command, settings, policy)
    if data is None:
        initial["revision"] = make_revision(actor, command, settings=settings, plan=plan_id, policy=policy)
    return FORMS[command](data, initial=initial, auto_id=f"id_{command}_{plan_id or 'form'}_%s")


def _overview():
    now = timezone.now()
    week = AIResponseRun.objects.filter(created_at__gte=now - timedelta(days=7))
    return {
        "tokens_week": week.aggregate(total=Sum("total_tokens"))["total"] or 0,
        "tokens_5h": week.filter(created_at__gte=now - timedelta(hours=5)).aggregate(total=Sum("total_tokens"))["total"] or 0,
        "active_users": week.values("student").distinct().count(),
        "blocked": AIUserAllowance.objects.filter(is_blocked=True).count(),
        "top_users": (
            week.values("student_id", "student__username", "student__first_name", "student__last_name")
            .annotate(tokens=Sum("total_tokens"), runs=Count("pk"))
            .order_by("-tokens", "student_id")[:10]
        ),
    }


def render_ai_control(request, context):
    settings = AISettings.current()
    actor = request.user
    plans = list(Plan.objects.order_by("order", "price", "pk"))
    policies = {row.plan_id: row for row in AIPlanPolicy.objects.order_by()}
    action = request.POST.get("action") if request.method == "POST" else None
    if request.method == "POST" and action is None:
        action = ""
    selected_plan = None
    bound = None
    preview = None
    error = ""
    status = 200

    if action == "confirm_change":
        confirmation = ConfirmAIChangeForm(request.POST)
        if confirmation.is_valid():
            try:
                result = confirm_change(request=request, **confirmation.cleaned_data)
            except ValidationError as exc:
                error = exc.messages[0]
                status = 409 if isinstance(exc, ChangeConflict) else 400
            else:
                messages.success(request, result)
                return redirect("backoffice_ai_control")
        else:
            error = "Amalni bajarish uchun o‘zgarishni tasdiqlang."
            status = 400
    elif action in FORMS:
        if action == "save_policy":
            plan_ref = request.POST.get("plan_id")
            selected_plan = next((p.pk for p in plans if str(p.pk) == plan_ref), None)
        if action == "save_policy" and selected_plan is None:
            error, status = "Tarif topilmadi. Sahifani yangilang.", 400
        else:
            bound = _form(action, actor, settings, data=request.POST, plan_id=selected_plan,
                          policy=policies.get(selected_plan))
            if bound.is_valid():
                try:
                    preview = prepare_change(actor=actor, command=action, cleaned=bound.cleaned_data, plan=selected_plan)
                except ValidationError as exc:
                    bound.add_error(None, exc)
                    if isinstance(exc, ChangeConflict):
                        status = 409
                    elif exc.messages != [NO_CHANGES]:
                        status = 400
            else:
                status = 400
    elif action is not None:
        error, status = "Bunday amal mavjud emas.", 400

    if preview is not None:
        context.update(preview=preview, confirmation=ConfirmAIChangeForm(initial={"approval": preview.approval}))
    else:
        if status == 409 and not error:
            error = "Avvalgi forma eskirgan. Yangi holatni oching."
        for command in ("save_settings", "save_advanced", "apply_event"):
            context[command] = bound if action == command else _form(command, actor, settings)
        rows = []
        for plan in plans:
            policy = policies.get(plan.pk)
            rows.append({
                "plan": plan,
                "form": bound if selected_plan == plan.pk else _form(
                    "save_policy", actor, settings, plan_id=plan.pk, policy=policy,
                ),
                "has_policy": policy is not None and policy.is_active,
            })
        context.update(
            ai_settings=settings,
            usage=_overview(),
            plan_rows=rows,
            error=error,
            active_section=action,
            recent_events=AIUsageResetEvent.objects.select_related("cohort", "plan", "created_by")[:8],
            audit_events=SystemAuditEvent.objects.filter(action__in=(
                "ai.limits.update", "ai.settings.update", "ai.plan_policy.update", "ai.usage.reset", "ai.usage.bonus",
            ))[:8],
        )
    return render(request, "backoffice/ai_control.html", context, status=status)
