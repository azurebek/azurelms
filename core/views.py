from datetime import timedelta

from django.contrib import messages
from core.audit import (
    audit_trail_for,
    audit_trail_for_action,
    record_audit_event,
)
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.utils.timesince import timesince
from django.utils import timezone

from blog.models import BlogPost
from cohorts.models import Cohort, Enrollment, PaymentReceipt, enrollment_active_access_q
from courses.models import Course, Exam, ExamSection, Lesson, LessonProgress, Module
from messenger.models import ChatRoom
from messenger.rag import get_rag_index_status
from subscriptions.models import PromoCode
from frontend.models import LandingPage, SiteSettings

from .backoffice_forms import (
    CourseBackofficeForm,
    ExamBackofficeForm,
    ExamSectionBackofficeForm,
    LessonBackofficeForm,
)
from .brand_forms import BrandSettingsForm
from .landing_forms import LandingPageForm
from .control_center import build_control_center_snapshot
from . import frontend_v1_editors as editor_v1
from . import system_states
from .access import (
    is_backoffice_user as _is_backoffice_user,
    is_control_center_owner as _is_control_center_owner,
    teacher_course_queryset,
)
from .backoffice_capabilities import (
    FINANCE_RECEIPT_REVIEW,
    LEARNER_PII_VIEW,
    capability_required,
    has_capability,
)


def _safe_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _backoffice_counts(user=None):
    User = get_user_model()
    pending_receipts_count = PaymentReceipt.objects.filter(is_verified=False).count()
    pending_posts_count = BlogPost.objects.exclude(status=BlogPost.STATUS_PUBLISHED).count()
    students_count = User.objects.filter(is_staff=False, is_superuser=False).count()
    teachers_count = User.objects.filter(is_staff=True, is_superuser=False).count()
    admins_count = User.objects.filter(is_superuser=True).count()
    return {
        "users": students_count + teachers_count + admins_count,
        "students": students_count,
        "teachers": teachers_count,
        "admins": admins_count,
        "courses": (
            teacher_course_queryset(user).count()
            if user is not None
            else Course.objects.count()
        ),
        "lessons": Lesson.objects.count(),
        "exams": Exam.objects.count(),
        "cohorts": Cohort.objects.count(),
        "pending_receipts": pending_receipts_count,
        "pending_posts": pending_posts_count,
        "promo_codes": PromoCode.objects.count(),
        "chat_rooms": ChatRoom.objects.count(),
        "completed_lessons": LessonProgress.objects.filter(is_completed=True).count(),
    }


def _backoffice_context(active, user=None):
    return {
        "active_nav": "backoffice",
        "bo_active": active,
        "counts": _backoffice_counts(user),
    }


def page_not_found(request, exception=None):
    return system_states.render_state("errors/404.html", status=404, state="404")


def permission_denied(request, exception=None):
    return system_states.render_state(
        "errors/403.html", status=403, state="403", context={"login_url": system_states.login_url_for(request)}
    )


def server_error(request):
    # Baza yiqilgan bo'lishi mumkin: 500 hech narsani o'qimaydi (PUB1.7a).
    return system_states.render_state(
        "errors/500.html", status=500, state="500", allow_db=False,
        context={"retry_url": system_states.retry_url(request)},
    )


def maintenance(request):
    """503; `Retry-After` faqat owner kutish vaqtini belgilagan bo'lsa (taxmin qilinmaydi)."""
    minutes = system_states.maintenance_retry_after_minutes()
    return system_states.render_state(
        "errors/maintenance.html", status=503, state="maintenance",
        context={"retry_after_minutes": minutes, "retry_url": "/"},
        headers={"Retry-After": str(minutes * 60)} if minutes else None,
    )


def offline(request):
    return system_states.render_state("errors/offline.html", status=200, state="offline")


@login_required
@user_passes_test(_is_control_center_owner)
def backoffice_control(request):
    """Owner-only, read-only operational control-plane snapshot."""
    context = {
        "active_nav": "backoffice",
        "bo_active": "control",
        "counts": {},
        "snapshot": build_control_center_snapshot(),
    }
    return render(request, "backoffice/control_center.html", context)


@login_required
@user_passes_test(_is_control_center_owner)
def backoffice_brand(request):
    """Owner-only canonical brand and logo control surface."""
    brand_settings = SiteSettings.load()
    if request.method == "POST":
        form = BrandSettingsForm(request.POST, request.FILES, instance=brand_settings)
        if form.is_valid():
            changed_fields = form.changed_brand_fields
            if changed_fields:
                with transaction.atomic():
                    brand_settings = form.save()
                    field_labels = [form.fields[name].label for name in changed_fields]
                    reason = form.cleaned_data["change_reason"].strip()
                    record_audit_event(
                        action="brand.update",
                        request=request,
                        target=brand_settings,
                        target_label="Markaziy brend",
                        reason=reason,
                        after={"changed_fields": ", ".join(field_labels)},
                    )
                messages.success(request, "Brend yangilandi. Barcha ulangan logo yuzalari endi shu qiymatni oladi.")
            else:
                messages.info(request, "Brend qiymatlarida o'zgarish topilmadi; hech narsa yozilmadi.")
            return redirect("backoffice_brand")
    else:
        form = BrandSettingsForm(instance=brand_settings)

    context = {
        "active_nav": "backoffice",
        "bo_active": "brand",
        "counts": {},
        "form": form,
        "brand_settings": brand_settings,
        "recent_brand_changes": audit_trail_for(brand_settings),
    }
    return render(request, "backoffice/brand_control.html", context)


@login_required
@user_passes_test(_is_control_center_owner)
def backoffice_ai_kill_switch(request):
    """Owner-only AI kill switch — remote chaqiruvlarni bir tugma bilan to'xtatadi.

    Bu budjet sozlamasi emas: o'chirilganda `reserve_supply()` har qanday
    remote AI chaqirig'ini tarmoqdan **oldin** rad etadi (chat, grounding,
    SmartForm, bot demo, embedding). Shoshilinch holat uchun, masalan kvota
    kutilmaganda yonib ketsa (A2).
    """
    from aicontrol.models import AISettings
    from core.kill_switch_forms import AIKillSwitchForm

    policy = AISettings.load()
    if request.method == "POST":
        form = AIKillSwitchForm(request.POST, instance=policy)
        if form.is_valid():
            if form.switch_changed:
                with transaction.atomic():
                    policy = form.save()
                    reason = form.cleaned_data["change_reason"].strip()
                    enabled = policy.ai_remote_calls_enabled
                    record_audit_event(
                        action="ai.kill_switch.enable" if enabled else "ai.kill_switch.disable",
                        request=request,
                        target=policy,
                        target_label="AI remote chaqiruvlari",
                        reason=reason,
                        before={"ai_remote_calls_enabled": not enabled},
                        after={"ai_remote_calls_enabled": enabled},
                    )
                messages.success(
                    request,
                    "AI remote chaqiruvlari yoqildi."
                    if policy.ai_remote_calls_enabled
                    else "AI remote chaqiruvlari to'xtatildi — yangi chaqiruvlar ketmaydi.",
                )
            else:
                messages.info(request, "Holat o'zgarmadi; hech narsa yozilmadi.")
            return redirect("backoffice_ai_kill_switch")
    else:
        form = AIKillSwitchForm(instance=policy)

    context = {
        "active_nav": "backoffice",
        "bo_active": "control",
        "counts": {},
        "form": form,
        "policy": policy,
        "recent_switch_changes": audit_trail_for(policy),
    }
    return render(request, "backoffice/ai_kill_switch.html", context)


@login_required
@user_passes_test(_is_control_center_owner)
def backoffice_runtime_settings(request):
    """Owner-only: operatsion qiymatlarni deploy'siz o'zgartirish (T0).

    Owner qarori (2026-09-11): «qotirib qo'yiladigan qiymatlar qo'yma... men
    admin paneldan o'zgartira olayin kerak bo'lganda.» Sahifada ikki guruh bor:
    Telegram yetkazish tezligi/qayta urinish siyosati va Control Center
    chiroqlarining chegaralari.

    **Nega Django admin emas.** Admin orqali tahrirlash operatsion o'zgarishni
    izsiz qoldiradi — `AISettingsAdmin` faqat `updated_by` ni yozadi. Bu yerda
    esa A2 mutation shartlari bajariladi: majburiy sabab, majburiy tasdiq,
    `SystemAuditEvent` va o'zgarish bo'lmasa hech narsa yozmaydigan no-op yo'l.
    """
    from bot.models import BotRuntimeSettings
    from core.models import OperationalSettings
    from core.runtime_settings_forms import (
        AuthThrottleSettingsForm,
        BotDeliverySettingsForm,
        CheckoutSettingsForm,
        MaintenanceSettingsForm,
        PublicIntentSettingsForm,
        DispatcherThresholdsForm,
        ExamReceiptSettingsForm,
        MaterialLibrarySettingsForm,
        OperationalThresholdsForm,
        ReminderSettingsForm,
    )
    from library.models import LibrarySettings
    from users.models import ReminderSettings

    delivery = BotRuntimeSettings.load()
    thresholds = OperationalSettings.load()
    reminders = ReminderSettings.load()
    library_settings = LibrarySettings.load()

    # Ikki forma bitta sahifada: qaysi biri yuborilgani `form_name` bilan
    # ajratiladi, aks holda bir formani saqlash ikkinchisini validatsiyadan
    # o'tmagan deb ko'rsatardi.
    groups = {
        "exam_receipts": {
            "form_class": ExamReceiptSettingsForm,
            "instance": thresholds,
            "action": "settings.exam_receipts.update",
            "label": "Imtihon texnik tasdiqlari sig‘imi",
            "message": "Imtihon jurnali sig‘imi saqlandi.",
        },
        "checkout": {
            "form_class": CheckoutSettingsForm,
            "instance": thresholds,
            "action": "settings.checkout.update",
            "label": "Checkout tasdiq muddati",
            "message": "Checkout tasdiq muddati saqlandi.",
        },
        "public_intent": {
            "form_class": PublicIntentSettingsForm,
            "instance": thresholds,
            "action": "settings.public_intent.update",
            "label": "Kursga qaytish havolasi muddati",
            "message": "Kursga qaytish havolasi muddati saqlandi.",
        },
        "maintenance": {
            "form_class": MaintenanceSettingsForm,
            "instance": thresholds,
            "action": "settings.maintenance.update",
            "label": "Texnik ishlar: qayta urinish vaqti",
            "message": "Texnik ishlar qayta urinish vaqti saqlandi.",
        },
        "auth_throttle": {
            "form_class": AuthThrottleSettingsForm,
            "instance": thresholds,
            "action": "settings.auth_throttle.update",
            "label": "Kirish urinishlari cheklovi",
            "message": "Kirish urinishlari cheklovi saqlandi.",
        },
        "delivery": {
            "form_class": BotDeliverySettingsForm,
            "instance": delivery,
            "action": "settings.bot_delivery.update",
            "label": "Telegram yetkazish sozlamasi",
            "message": "Yetkazish sozlamasi saqlandi.",
        },
        "thresholds": {
            "form_class": OperationalThresholdsForm,
            "instance": thresholds,
            "action": "settings.operational_thresholds.update",
            "label": "Operatsion chegaralar",
            "message": "Chegaralar saqlandi.",
        },
        "reminders": {
            "form_class": ReminderSettingsForm,
            "instance": reminders,
            "action": "settings.reminders.update",
            "label": "Eslatma sozlamasi",
            "message": "Eslatma sozlamasi saqlandi.",
        },
        "dispatcher": {
            "form_class": DispatcherThresholdsForm,
            "instance": thresholds,
            "action": "settings.dispatcher_thresholds.update",
            "label": "Bot kuzatuvi chegaralari",
            "message": "Bot kuzatuvi chegaralari saqlandi.",
        },
        "library": {
            "form_class": MaterialLibrarySettingsForm,
            "instance": library_settings,
            "action": "settings.material_library.update",
            "label": "Material kutubxonasi sozlamasi",
            "message": "Kutubxona sozlamasi saqlandi.",
        },
    }

    forms_out = {}
    submitted = request.POST.get("form_name") if request.method == "POST" else None

    for name, spec in groups.items():
        if submitted == name:
            form = spec["form_class"](request.POST, instance=spec["instance"])
            if form.is_valid():
                if form.settings_changed:
                    before, after = form.changed_values()
                    with transaction.atomic():
                        obj = form.save(commit=False)
                        obj.updated_by = request.user
                        # Several panels share one singleton. Do not overwrite
                        # unrelated values loaded before a concurrent panel save.
                        obj.save(update_fields=[*after, 'updated_by', 'updated_at'])
                        record_audit_event(
                            action=spec["action"],
                            request=request,
                            target=obj,
                            target_label=spec["label"],
                            reason=form.cleaned_data["change_reason"].strip(),
                            before=before,
                            after=after,
                        )
                    messages.success(request, spec["message"])
                else:
                    messages.info(request, "Qiymatlar o'zgarmadi; hech narsa yozilmadi.")
                return redirect("backoffice_runtime_settings")
            forms_out[name] = form
        else:
            forms_out[name] = spec["form_class"](instance=spec["instance"])

    context = {
        "active_nav": "backoffice",
        "bo_active": "control",
        "counts": {},
        "delivery_form": forms_out["delivery"],
        "thresholds_form": forms_out["thresholds"],
        "reminders_form": forms_out["reminders"],
        "dispatcher_form": forms_out["dispatcher"],
        "library_form": forms_out["library"],
        "checkout_form": forms_out["checkout"],
        "public_intent_form": forms_out["public_intent"],
        "maintenance_form": forms_out["maintenance"],
        "auth_throttle_form": forms_out["auth_throttle"],
        "exam_receipts_form": forms_out["exam_receipts"],
        "delivery": delivery,
        "thresholds": thresholds,
        "reminders": reminders,
        "library_settings": library_settings,
        "recent_changes": (
            list(audit_trail_for(delivery))
            + list(audit_trail_for(thresholds))
            + list(audit_trail_for(reminders))
            + list(audit_trail_for(library_settings))
        ),
    }
    return render(request, "backoffice/runtime_settings.html", context)


@login_required
@user_passes_test(_is_control_center_owner)
def backoffice_ai_cost(request):
    """Owner-only: AI sarfining pul ko'rinishi va narx snapshot'lari (A2).

    Sahifaning eng muhim vazifasi raqam ko'rsatish emas, **chalg'itmaslik**:
    narxlanmagan sarf "0" bo'lib ko'rinmasligi kerak. Free-tier'da aynan shu
    holat — pul sarflanmaydi, ammo kvota yeyiladi va u ham cheklov.
    """
    from aicontrol.models import AIModelPrice
    from core.ai_cost import cost_rollup, record_price
    from core.cost_forms import AIModelPriceForm

    if request.method == "POST":
        form = AIModelPriceForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            try:
                record_price(
                    provider=data["provider"],
                    model_name=data["model_name"],
                    input_per_million=data["input_per_million"],
                    output_per_million=data["output_per_million"],
                    currency=data["currency"],
                    effective_from=data["effective_from"],
                    note=data["note"],
                    reason=data["change_reason"],
                    request=request,
                )
            except IntegrityError:
                # Bir model uchun bir sanada bitta snapshot. Tahrirlash yo'q:
                # narx o'zgarsa boshqa sana bilan yangi qator yoziladi.
                messages.error(request, "Bu model uchun shu sanada snapshot allaqachon bor.")
            else:
                messages.success(request, "Narx snapshot'i yozildi.")
            return redirect("backoffice_ai_cost")
        messages.error(request, "Sabab va tasdiqlash majburiy.")
    else:
        form = AIModelPriceForm()

    context = {
        "active_nav": "backoffice",
        "bo_active": "control",
        "counts": {},
        "form": form,
        "rollup": cost_rollup(),
        "prices": AIModelPrice.objects.all()[:20],
    }
    return render(request, "backoffice/ai_cost.html", context)


@login_required
@user_passes_test(_is_control_center_owner)
def backoffice_feature_flags(request):
    """Owner-only: registrda e'lon qilingan flaglarni ko'rish va o'zgartirish (A2).

    Ilgari yagona flag AI kill switch edi — qattiq yozilgan bitta maydon.
    Bu sahifa `core/flags.py` dagi registrni ko'rsatadi: har flagning joriy
    holati, e'lon qilingan default'i va o'chirilganda nima bo'lishi.
    """
    from aicontrol.models import FeatureFlag
    from core.flag_forms import FeatureFlagForm
    from core.flags import FLAG_REGISTRY, flag_by_slug, flag_enabled, set_flag

    if request.method == "POST":
        form = FeatureFlagForm(request.POST)
        if form.is_valid():
            slug = form.cleaned_data["slug"]
            changed = set_flag(
                slug,
                enabled=form.cleaned_data["enabled"],
                reason=form.cleaned_data["change_reason"],
                request=request,
            )
            if changed:
                messages.success(request, f"«{flag_by_slug(slug).label}» yangilandi.")
            else:
                messages.info(request, "Qiymat o'zgarmadi; hech narsa yozilmadi.")
            return redirect("backoffice_feature_flags")
        messages.error(request, "Sabab va tasdiqlash majburiy.")

    flags = [
        {
            "definition": definition,
            "enabled": flag_enabled(definition.slug),
            "overridden": FeatureFlag.objects.filter(slug=definition.slug).exists(),
        }
        for definition in FLAG_REGISTRY
    ]
    # Registrdan olib tashlangan, ammo DB'da qolgan qatorlar: ular hech narsani
    # boshqarmaydi, lekin ko'rinib tursin — aks holda jim chalg'itadi.
    known = {definition.slug for definition in FLAG_REGISTRY}
    orphans = list(
        FeatureFlag.objects.exclude(slug__in=known).values_list("slug", flat=True)
    )

    context = {
        "active_nav": "backoffice",
        "bo_active": "control",
        "counts": {},
        "flags": flags,
        "orphans": orphans,
    }
    return render(request, "backoffice/feature_flags.html", context)


@login_required
@user_passes_test(_is_control_center_owner)
def backoffice_ai_circuit_reset(request):
    """Owner-only: A8 circuit breaker cooldown'ini qo'lda tozalaydi.

    Circuit ketma-ket provider xatolaridan keyin ochiladi va bir soat yopiq
    turadi — bu to'g'ri himoya. Ammo sabab bartaraf etilganda (model
    almashtirildi, sozlama tuzatildi) owner uchun kutishdan boshqa yo'l yo'q
    edi: Django admin holatni faqat ko'rsatadi va u default o'chiq. Demo yoki
    dars paytida bu qabul qilib bo'lmaydi (A2).
    """
    from aicontrol.models import AISupplyState
    from core.circuit_forms import AICircuitResetForm

    state = AISupplyState.load()
    now = timezone.now()
    is_open = bool(state.circuit_open_until and state.circuit_open_until > now)

    if request.method == "POST":
        form = AICircuitResetForm(request.POST)
        if form.is_valid():
            if is_open:
                previous = state.circuit_open_until
                with transaction.atomic():
                    state.circuit_open_until = None
                    state.save(update_fields=["circuit_open_until"])
                    record_audit_event(
                        action="ai.circuit.reset",
                        request=request,
                        target=state,
                        target_label="AI supply circuit breaker",
                        reason=form.cleaned_data["change_reason"].strip(),
                        before={"circuit_open_until": previous.isoformat()},
                        after={"circuit_open_until": None},
                    )
                messages.success(request, "Cooldown tozalandi — AI chaqiruvlari qayta ochildi.")
            else:
                messages.info(request, "Circuit allaqachon yopiq edi; hech narsa yozilmadi.")
            return redirect("backoffice_ai_circuit_reset")
    else:
        form = AICircuitResetForm()

    minutes_left = 0
    if is_open:
        minutes_left = max(0, int((state.circuit_open_until - now).total_seconds() // 60))

    context = {
        "active_nav": "backoffice",
        "bo_active": "control",
        "counts": {},
        "form": form,
        "state": state,
        "circuit_is_open": is_open,
        "minutes_left": minutes_left,
        "recent_resets": audit_trail_for(state),
    }
    return render(request, "backoffice/ai_circuit_reset.html", context)


@login_required
@user_passes_test(_is_control_center_owner)
def backoffice_dead_letter(request):
    """Owner-only: terminal bo'lgan Telegram xabarlarini navbatga qaytaradi (T6).

    PR #101 dead-letter'ni qurdi, qaytarish amalini qurmadi — ya'ni xabar
    navbatda abadiy o'lik yotardi va uni qaytarishning yagona yo'li SQL yozish
    edi. `05-launch-ops.md` §2 buni ochiq qarz deb yozgan: «Outbox replay
    auditlanmagan, chunki bunday amal hali mavjud emas.»

    A2 shartlari: majburiy sabab, majburiy tasdiq, `SystemAuditEvent` va
    o'zgarish bo'lmasa hech narsa yozmaydigan no-op yo'l. Qo'shimcha shart —
    `permanent` turdagi qator uchun ikkinchi tasdiq (formada).

    **Nega audit yozuvi bu yerda, servisda emas.** `bot/dead_letter.py` sof:
    u nimani o'zgartirganini aytadi, kim va nega so'raganini bilmaydi.
    Aktor, sabab va request kontekstini faqat yuza biladi, va `core/audit.py`
    ledgerga yozishning yagona nuqtasi bo'lib qoladi.
    """
    from bot.dead_letter import counts, replay, snapshot_for_audit, visible_rows
    from bot.runtime_settings import current_policy
    from core.dead_letter_forms import DeadLetterReplayForm
    from core.student_support_return import support_return_context
    from core.student_support_service import support_student_queryset
    from django.http import HttpResponseBadRequest
    from django.utils.cache import patch_cache_control
    from urllib.parse import urlencode
    from users.models import Notification

    selected_student = None
    selected_notification = None
    filters = {}
    try:
        for key in ('student', 'notification'):
            values = request.GET.getlist(key)
            if values:
                if (len(values) != 1 or not values[0].isascii() or not values[0].isdecimal()
                        or len(values[0]) > 18 or int(values[0]) < 1):
                    raise ValueError
                filters[key] = int(values[0])
        if 'notification' in filters and 'student' not in filters:
            raise ValueError
    except ValueError:
        response = HttpResponseBadRequest('Xabar tanlovi noto‘g‘ri. O‘quvchi kartasidan qayta oching.')
        patch_cache_control(response, private=True, no_store=True)
        return response
    if 'student' in filters:
        selected_student = get_object_or_404(support_student_queryset(request.user), pk=filters['student'])
    if 'notification' in filters:
        selected_notification = get_object_or_404(
            Notification.objects.only('pk'), pk=filters['notification'], recipient=selected_student)
    support_context = (support_return_context(request, selected_student.pk)
                       if selected_student is not None else {})
    scope = {'student_id': selected_student.pk if selected_student else None,
             'notification_id': selected_notification.pk if selected_notification else None}

    limit = current_policy().dead_letter_replay_limit
    rows = visible_rows(limit=limit, **scope)
    summary = counts(**scope)

    if request.method == "POST":
        form = DeadLetterReplayForm(request.POST, available=rows, limit=limit)
        if form.is_valid():
            selected = form.selected_rows()
            before = snapshot_for_audit(selected)
            # Qaytarish va audit **bitta** tranzaksiyada: `core/audit.py`
            # ning qoidasi — audit yozilmasa o'zgarishning o'zi ham
            # qaytarilishi kerak, chunki "amal bajarildi, lekin kim qilgani
            # noma'lum" holati ledgerning maqsadini yo'qqa chiqaradi.
            # `replay()` ning ichki `atomic()` i bu yerda savepoint bo'ladi.
            with transaction.atomic():
                result = replay(keys=form.cleaned_data["rows"], limit=limit)
                if result.total_replayed:
                    record_audit_event(
                        action="telegram.dead_letter.replay",
                        request=request,
                        target_label="Telegram dead-letter replay",
                        reason=form.cleaned_data["change_reason"].strip(),
                        before=before,
                        after={
                            "replayed": result.total_replayed,
                            "dm": result.replayed.get("dm", 0),
                            "group": result.replayed.get("group", 0),
                            "permanent": result.permanent,
                            "skipped": result.skipped,
                        },
                    )
            if result.total_replayed:
                messages.success(
                    request,
                    f"{result.total_replayed} xabar navbatga qaytarildi.",
                )
                if result.permanent:
                    messages.warning(
                        request,
                        f"Shundan {result.permanent} tasi «hech qachon tuzalmaydi» "
                        "turida edi — blok yechilmagan bo'lsa ular yana o'sha "
                        "xato bilan qaytadi.",
                    )
                if result.skipped:
                    messages.info(
                        request,
                        f"{result.skipped} qator o'tkazib yuborildi: ular "
                        "allaqachon navbatga qaytgan edi.",
                    )
            else:
                # No-op yo'l: hech narsa o'zgarmadi, ya'ni ledgerga ham
                # yozilmaydi. Aks holda audit tarixi hech narsa qilmagan
                # bosishlar bilan to'lib ketardi.
                messages.info(
                    request,
                    "Tanlangan xabarlar allaqachon navbatda; hech narsa yozilmadi.",
                )
            if support_context:
                return redirect(support_context['support_return_url'])
            return redirect(reverse('backoffice_dead_letter') + ('?' + urlencode(filters) if filters else ''))
    else:
        form = DeadLetterReplayForm(available=rows, limit=limit)

    context = {
        "active_nav": "backoffice",
        "bo_active": "control",
        "counts": {},
        "form": form,
        "rows": rows,
        "summary": summary,
        "limit": limit,
        # Ro'yxat chegara bilan qirqilgan bo'lsa owner buni bilishi kerak:
        # aks holda «hammasini qaytardim» degan xato xulosa chiqarardi.
        "truncated": max(0, summary["total"] - len(rows)),
        "recent_replays": audit_trail_for_action("telegram.dead_letter.replay"),
        "delivery_student": selected_student,
        "delivery_notification": selected_notification,
        **support_context,
    }
    response = render(request, "backoffice/dead_letter.html", context)
    patch_cache_control(response, private=True, no_store=True)
    return response


@login_required
@user_passes_test(_is_control_center_owner)
def backoffice_landing(request):
    """Owner-only bosh sahifa (landing) matn editori."""
    landing = LandingPage.load()
    if request.method == "POST":
        form = LandingPageForm(request.POST, instance=landing)
        if form.is_valid():
            changed_fields = form.changed_landing_fields
            if changed_fields:
                with transaction.atomic():
                    landing = form.save()
                    field_labels = [form.fields[name].label for name in changed_fields]
                    reason = form.cleaned_data["change_reason"].strip()
                    record_audit_event(
                        action="landing.update",
                        request=request,
                        target=landing,
                        target_label="Bosh sahifa",
                        reason=reason,
                        after={"changed_fields": ", ".join(field_labels)},
                    )
                messages.success(request, "Bosh sahifa yangilandi. O'zgarishlar saytda darhol ko'rinadi.")
            else:
                messages.info(request, "Bosh sahifa qiymatlarida o'zgarish topilmadi; hech narsa yozilmadi.")
            return redirect("backoffice_landing")
    else:
        form = LandingPageForm(instance=landing)

    context = {
        "active_nav": "backoffice",
        "bo_active": "landing",
        "counts": {},
        "form": form,
        "recent_landing_changes": audit_trail_for(landing),
    }
    return render(request, "backoffice/landing_editor.html", context)


def _private_support_handoff(view):
    """Do not retain a focused learner's decision page or its error response."""
    from functools import wraps
    from django.core.exceptions import PermissionDenied
    from django.http import Http404, HttpResponse
    from django.utils.cache import patch_cache_control

    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not any(key in request.GET for key in ('enrollment', 'receipt', 'lesson')):
            return view(request, *args, **kwargs)
        try:
            response = view(request, *args, **kwargs)
        except Http404:
            response = HttpResponse('Sahifa topilmadi.', status=404)
        except PermissionDenied:
            response = HttpResponse('Bu amal uchun ruxsat yo‘q.', status=403)
        patch_cache_control(response, private=True, no_store=True)
        return response
    return wrapped


@_private_support_handoff
@login_required
@capability_required(FINANCE_RECEIPT_REVIEW)
def backoffice_receipts(request):
    """To'lov cheklarini web'dan tasdiqlash yoki rad etish.

    Bu yuza yo'q edi va bo'shliq amaliy: Django admin default o'chiq
    (`ENABLE_LEGACY_ADMIN=False`, `/admin/` → 404), backoffice esa kutayotgan
    cheklarni faqat **ko'rsatardi**. Ya'ni chekni tasdiqlashning yagona yo'li
    Telegram bot edi — bot ishlamasa yoki owner hisobi ulanmagan bo'lsa,
    kelgan pulni qabul qilib bo'lmasdi.

    Qaror mantig'i bu yerda emas: `cohorts/receipt_service.py` da, ya'ni bot
    bilan bir xil ruxsat, audit va bildirishnoma ishlaydi.
    """
    from aicontrol.models import SystemAuditEvent
    from cohorts.models import PaymentReceipt
    from cohorts.receipt_service import reject_receipt, verify_receipt
    from core.flags import flag_enabled
    from core.receipt_forms import ReceiptDecisionForm
    from django.http import Http404
    from urllib.parse import urlencode

    def selected_id(params, key):
        value = params.get(key, '')
        if (len(params.getlist(key)) != 1 or not value.isascii()
                or not value.isdecimal() or len(value) > 18 or int(value) < 1):
            raise Http404
        return int(value)

    selected_enrollment = None
    selected_receipt = None
    selected_lesson = None
    support_return_url = ''
    if ('receipt' in request.GET or 'lesson' in request.GET) and 'enrollment' not in request.GET:
        raise Http404
    if 'enrollment' in request.GET:
        selected_enrollment = get_object_or_404(
            Enrollment.objects.select_related('student', 'cohort__course'),
            pk=selected_id(request.GET, 'enrollment'),
            cohort__course__in=teacher_course_queryset(request.user),
        )
        if 'receipt' in request.GET:
            selected_receipt = get_object_or_404(
                PaymentReceipt, pk=selected_id(request.GET, 'receipt'), enrollment=selected_enrollment,
            )
        if 'lesson' in request.GET:
            selected_lesson = get_object_or_404(
                Lesson, pk=selected_id(request.GET, 'lesson'),
                module__course_id=selected_enrollment.cohort.course_id,
            )
        if request.method == 'POST':
            posted_receipt = get_object_or_404(
                PaymentReceipt, pk=selected_id(request.POST, 'receipt_id'), enrollment=selected_enrollment,
            )
            if selected_receipt is not None and selected_receipt.pk != posted_receipt.pk:
                raise Http404
        if flag_enabled('backoffice_student_support'):
            support_params = {'course': selected_enrollment.cohort.course_id}
            if selected_lesson is not None:
                support_params['lesson'] = selected_lesson.pk
            support_return_url = reverse('backoffice_workspace_student', kwargs={
                'student_id': selected_enrollment.student_id,
            }) + '?' + urlencode(support_params)

    if request.method == "POST":
        form = ReceiptDecisionForm(request.POST)
        if form.is_valid():
            action = form.cleaned_data["action"]
            reason = form.cleaned_data["change_reason"].strip()
            decide = verify_receipt if action == ReceiptDecisionForm.ACTION_VERIFY else reject_receipt
            decision = decide(
                form.cleaned_data["receipt_id"],
                request.user,
                source=SystemAuditEvent.SOURCE_WEB,
                reason=reason,
                request=request,
            )
            if decision.ok:
                messages.success(request, decision.message)
            else:
                messages.error(request, decision.message)
        else:
            messages.error(
                request, "Sabab va tasdiqlash majburiy — qaror qabul qilinmadi."
            )
        if selected_enrollment is not None:
            # Rejection deletes the receipt; keep the stable membership focus.
            redirect_params = {'enrollment': selected_enrollment.pk}
            if selected_lesson is not None:
                redirect_params['lesson'] = selected_lesson.pk
            return redirect(reverse('backoffice_receipts') + '?' + urlencode(redirect_params))
        return redirect("backoffice_receipts")

    receipts = PaymentReceipt.objects.all()
    if selected_enrollment is not None:
        receipts = receipts.filter(enrollment=selected_enrollment)
    if selected_receipt is not None:
        receipts = receipts.filter(pk=selected_receipt.pk)
    pending = (
        receipts.filter(is_verified=False)
        .select_related("enrollment__student", "enrollment__cohort__course", "enrollment__plan")
        .order_by("submitted_at")
    )
    recent = (
        receipts.filter(is_verified=True)
        .select_related("enrollment__student", "enrollment__cohort__course")
        .order_by("-submitted_at")[:10]
    )
    return render(
        request,
        "backoffice/receipts.html",
        {
            "pending_receipts": pending,
            "recent_receipts": recent,
            "form": ReceiptDecisionForm(),
            "active_nav": "receipts",
            "selected_enrollment": selected_enrollment,
            "support_return_url": support_return_url,
        },
    )


@login_required
@user_passes_test(_is_backoffice_user)
def backoffice_dashboard(request):
    from core.flags import flag_enabled
    if request.method == 'GET' and flag_enabled('backoffice_course_workspace'):
        return redirect('backoffice_workspace_home')
    # Eski bosh sahifa global statistika, tushum, kutilayotgan cheklar va oxirgi
    # ro'yxatdan o'tganlarni birga ko'rsatadi — uchala capability ham kerak.
    # Oddiy xodim (kurs ustozi ham) bularni ko'rmaydi (DASH1.0a). Menyu ham
    # shu funksiyaga qarab havola ko'rsatadi.
    from core.backoffice_navigation import can_open_legacy_dashboard

    if not can_open_legacy_dashboard(request.user):
        raise PermissionDenied
    today = timezone.localdate()
    week_start = today - timedelta(days=6)
    User = get_user_model()

    active_enrollments = Enrollment.objects.with_active_access()
    total_enrollments = Enrollment.objects.count()
    completed_enrollments = Enrollment.objects.filter(
        completion_state=Enrollment.COMPLETION_STATE_COMPLETED,
    ).count()
    completion_rate = round((completed_enrollments / total_enrollments) * 100) if total_enrollments else 0

    pending_receipts = PaymentReceipt.objects.filter(is_verified=False).select_related(
        "enrollment__student",
        "enrollment__cohort__course",
    ).order_by("submitted_at")
    recent_users = User.objects.filter(is_staff=False, is_superuser=False).order_by("-date_joined")[:5]
    weekly_revenue = (
        PaymentReceipt.objects.filter(is_verified=True, submitted_at__date__gte=week_start)
        .aggregate(total=Sum("amount"))
        .get("total")
        or 0
    )
    today_revenue = (
        PaymentReceipt.objects.filter(is_verified=True, submitted_at__date=today)
        .aggregate(total=Sum("amount"))
        .get("total")
        or 0
    )
    pending_receipts_count = pending_receipts.count()
    pending_posts_count = BlogPost.objects.exclude(status=BlogPost.STATUS_PUBLISHED).count()
    rag_status = get_rag_index_status()

    context = {
        "active_nav": "backoffice",
        "today": today,
        "kpis": {
            "active_students": active_enrollments.values("student").distinct().count(),
            "today_revenue": today_revenue,
            "new_signups": User.objects.filter(date_joined__date=today, is_staff=False, is_superuser=False).count(),
            "completion_rate": completion_rate,
        },
        "counts": {
            "students": User.objects.filter(is_staff=False, is_superuser=False).count(),
            "teachers": User.objects.filter(is_staff=True, is_superuser=False).count(),
            "admins": User.objects.filter(is_superuser=True).count(),
            "courses": teacher_course_queryset(request.user).count(),
            "lessons": Lesson.objects.count(),
            "exams": Exam.objects.count(),
            "cohorts": Cohort.objects.count(),
            "pending_receipts": pending_receipts_count,
            "pending_posts": pending_posts_count,
            "promo_codes": PromoCode.objects.count(),
            "chat_rooms": ChatRoom.objects.count(),
            "completed_lessons": LessonProgress.objects.filter(is_completed=True).count(),
        },
        "attention_count": pending_receipts_count + pending_posts_count,
        "pending_receipts": pending_receipts[:4],
        "recent_users": recent_users,
        "active_cohorts": Cohort.objects.filter(is_active=True).select_related("course").order_by("start_date")[:4],
        "weekly_revenue": weekly_revenue,
        "sparkline": [38, 52, 44, 68, 60, 78, 92],
        "rag_status": rag_status,
    }
    return render(request, "backoffice/dashboard.html", context)


@login_required
def backoffice_chats(request):
    """Yopiq (fail-closed) — hamma uchun, jumladan superuser uchun ham (DASH1.0a).

    Bu sahifa barcha chatlarning oxirgi xabar matnini ko'rsatardi va xabar
    matni hamda participant emaili bo'yicha qidirardi. Xodimga suhbat
    metamaʼlumotini ko'rsatish qoidasi Messenger egalik qiladigan selector
    (MSG1.0d) orqali keladi; u yo'q ekan, sahifa hech kimga ochilmaydi.
    """
    raise PermissionDenied


@login_required
@user_passes_test(_is_backoffice_user)
def backoffice_courses(request):
    from core.flags import flag_enabled
    if request.method == 'GET' and flag_enabled('backoffice_course_workspace'):
        target = reverse('backoffice_workspace_courses')
        query = request.GET.urlencode()
        return redirect(target + ('?' + query if query else ''))
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "all")
    if status not in {"all", "active", "draft"}:
        status = "all"

    course_scope = teacher_course_queryset(request.user)
    course_stats = course_scope.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(is_active=True)),
        draft=Count("id", filter=Q(is_active=False)),
    )
    course_stats["lessons"] = Lesson.objects.filter(module__course__in=course_scope).count()

    courses = course_scope.select_related("instructor").annotate(
        annotated_modules_count=Count("modules", distinct=True),
        annotated_lessons_count=Count("modules__lessons", distinct=True),
        annotated_cohorts_count=Count("cohorts", distinct=True),
        annotated_students_count=Count(
            "cohorts__members",
            filter=enrollment_active_access_q(prefix="cohorts__members__"),
            distinct=True,
        ),
    )
    if query:
        courses = courses.filter(
            Q(title__icontains=query)
            | Q(instructor__first_name__icontains=query)
            | Q(instructor__last_name__icontains=query)
            | Q(instructor__username__icontains=query)
        )
    if status == "active":
        courses = courses.filter(is_active=True)
    elif status == "draft":
        courses = courses.filter(is_active=False)

    page_obj = Paginator(courses.order_by("-created_at", "-pk"), 12).get_page(
        request.GET.get("page")
    )
    context = {
        **_backoffice_context("courses", request.user),
        "course_stats": course_stats,
        "filters": {"q": query, "status": status},
        "page_obj": page_obj,
    }
    params = request.GET.copy()
    params.pop('page', None)
    context['querystring'] = params.urlencode()
    return editor_v1.render_editor(request, 'list', context)


@login_required
@user_passes_test(_is_backoffice_user)
@transaction.atomic
def backoffice_course_editor(request, course_id=None):
    scope = teacher_course_queryset(request.user)
    if request.method == 'POST':
        scope = scope.select_for_update()
    course = (
        get_object_or_404(scope, pk=course_id)
        if course_id
        else None
    )
    error = editor_v1.write_error(request, editor_v1.revision(request.user, course, 'course')) if request.method == 'POST' else None
    form = CourseBackofficeForm(request.POST if request.method == 'POST' else None, instance=course, user=request.user)
    if not course and not form.initial.get("instructor"):
        form.initial["instructor"] = request.user.pk
    if not course and editor_v1.enabled(request):
        form.initial['is_active'] = False

    valid = form.is_valid() if request.method == 'POST' else False
    if error:
        form.add_error(None, error[0])
    if request.method == "POST" and valid and not error:
        course = form.save(commit=False)
        if "save_draft" in request.POST:
            course.is_active = False
        if not course.instructor_id:
            course.instructor = request.user
        course.save()
        if not course.modules.exists():
            Module.objects.create(course=course, title="1. Boshlanish", order=1)
        messages.success(request, "Kurs saqlandi.")
        return redirect("backoffice_course_edit", course_id=course.pk)

    if course and request.method == 'POST':
        course.refresh_from_db()
    modules = (
        course.modules.prefetch_related("lessons").order_by("order")
        if course
        else Module.objects.none()
    )
    lessons_count = Lesson.objects.filter(module__course=course).count() if course else 0
    students_count = (
        Enrollment.objects.with_active_access()
        .filter(cohort__course=course)
        .values("student")
        .distinct()
        .count()
        if course
        else 0
    )
    context = {
        **_backoffice_context("courses", request.user),
        "course": course,
        "form": form,
        "modules": modules,
        "lessons_count": lessons_count,
        "students_count": students_count,
        "editor_conflict": bool(error and error[1] == 409),
    }
    status = error[1] if error else (400 if request.method == 'POST' and editor_v1.enabled(request) else 200)
    return editor_v1.render_editor(request, 'course', context, status=status)


@login_required
@user_passes_test(_is_backoffice_user)
@transaction.atomic
def backoffice_lesson_editor(request, lesson_id=None):
    """Dars muharriri — faqat foydalanuvchining **o'z** kursidagi darslar.

    Ilgari bu yerda scope umuman yo'q edi: yonidagi `backoffice_courses` va
    `backoffice_course_editor` `teacher_course_queryset()` ni ishlatardi, dars
    muharriri esa butun `Lesson.objects` ni ochardi. Ya'ni har qanday `is_staff`
    begona kursning darsini ocha va **saqlay** olardi, `module` ro'yxati esa
    bazadagi hamma modulni ko'rsatardi — darsni boshqa kursga ko'chirish ham
    mumkin edi. Default-deny qoidasi (`launch-plan/05-launch-ops.md`) bu yuzaga
    ham tegishli.

    Rad etish `404`: `403` begona kursda shu ID li dars borligini tasdiqlab
    qo'yardi (`library/backoffice_views.py::_editable_lesson` bilan bir xil).
    """
    scoped_lessons = Lesson.objects.filter(
        module__course__in=teacher_course_queryset(request.user)
    )
    # V1 makes selection explicit; OFF retains the original first-lesson route.
    if not lesson_id and editor_v1.enabled(request) and scoped_lessons.exists():
        if request.method == 'POST':
            return editor_v1.render_editor(request, 'conflict', {
                'editor_error': 'Avval aniq darsni tanlang. Hech narsa saqlanmadi.',
                'reload_url': request.path,
            }, status=409)
        return editor_v1.lesson_index(request, _backoffice_context('lessons', request.user))
    if request.method == 'POST':
        scoped_lessons = scoped_lessons.select_for_update()
    else:
        scoped_lessons = scoped_lessons.select_related('module__course')
    lesson = (
        get_object_or_404(scoped_lessons, pk=lesson_id)
        if lesson_id
        else scoped_lessons.order_by("module__course__title", "module__order", "order").first()
    )
    error = editor_v1.write_error(request, editor_v1.revision(request.user, lesson, 'lesson')) if request.method == 'POST' else None
    form = LessonBackofficeForm(request.POST if request.method == 'POST' else None, instance=lesson, user=request.user)

    valid = form.is_valid() if request.method == 'POST' else False
    if error:
        form.add_error(None, error[0])
    if request.method == "POST" and valid and not error:
        lesson = form.save()
        messages.success(request, "Dars saqlandi.")
        return redirect("backoffice_lesson_edit", lesson_id=lesson.pk)

    if lesson and request.method == 'POST':
        lesson.refresh_from_db()
    courses = (
        teacher_course_queryset(request.user)
        .prefetch_related("modules__lessons")
        .order_by("title")
    )
    assignments = list(lesson.assignments.all()) if lesson else []
    quizzes = list(lesson.quizzes.all()) if lesson else []
    # Kutubxona biriktirmalari. Import funksiya ichida: `library` `courses` ga
    # tayanadi, ya'ni modul darajasidagi import halqa yasashi mumkin.
    materials = []
    material_forms = []
    if lesson is not None:
        from library.backoffice_forms import LessonMaterialForm
        from library.services import teacher_materials

        materials = list(teacher_materials(lesson))
        material_forms = [
            (material, LessonMaterialForm(instance=material, auto_id=f'material_{material.pk}_%s'))
            for material in materials
        ]
    context = {
        **_backoffice_context("lessons", request.user),
        "lesson": lesson,
        "form": form,
        "courses": courses,
        "assignments": assignments,
        "quizzes": quizzes,
        "materials": materials,
        "material_forms": material_forms,
        "editor_conflict": bool(error and error[1] == 409),
    }
    status = error[1] if error else (400 if request.method == 'POST' and editor_v1.enabled(request) else 200)
    if not lesson and request.method == 'GET' and editor_v1.enabled(request):
        return editor_v1.lesson_index(request, context)
    return editor_v1.render_editor(request, 'lesson', context, status=status)


@login_required
@user_passes_test(_is_backoffice_user)
@never_cache
def backoffice_exam_editor(request, exam_id=None):
    """Select an explicit exam/section and delegate every write to one service."""
    from urllib.parse import urlencode
    from django.core.exceptions import ValidationError
    from django.http import Http404, HttpResponseBadRequest, HttpResponseNotAllowed
    from courses import exam_authoring_service as authoring
    from courses.authoring_service import AuthoringConflict
    from courses.exam_readiness import exam_readiness_errors
    from core.flags import flag_enabled
    from core.backoffice_return import with_return

    def object_id(value):
        result = _safe_int(value)
        if result is None or result < 1:
            raise Http404
        return result

    if any(len(request.GET.getlist(name)) > 1 for name in ("course", "lesson", "section", "new", "page", "view")) or any(
        len(request.POST.getlist(name)) > 1 for name in ("section_id", "course", "editor_revision", "action", "confirmed")
    ):
        return HttpResponseBadRequest("Tanlov bir necha marta yuborilgan. Sahifani yangilab, qayta urinib ko‘ring.")
    courses = teacher_course_queryset(request.user).order_by("title", "pk")
    scoped_exams = Exam.objects.select_related("course").filter(course__in=courses)
    exam = get_object_or_404(scoped_exams, pk=exam_id) if exam_id else None
    course_value = request.GET.get("course")
    course = get_object_or_404(courses, pk=object_id(course_value)) if course_value else (exam.course if exam else None)
    if exam and course.pk != exam.course_id:
        raise Http404
    lesson_value = request.GET.get("lesson")
    lesson = get_object_or_404(Lesson, pk=object_id(lesson_value), module__course=course) if lesson_value else None
    query = {"course": course.pk} if course else {}
    if lesson:
        query["lesson"] = lesson.pk
    list_url = with_return(request, reverse("backoffice_exams") + ("?" + urlencode(query) if query else ""))
    from core.backoffice_navigation import can_open_legacy_dashboard

    # Ruxsati yo'q ustoz 403 ga emas, o'z bosh sahifasiga qaytadi (DASH1.0a).
    back_url = reverse("backoffice_dashboard" if can_open_legacy_dashboard(request.user) else "teacher_dashboard")
    if course:
        if flag_enabled("backoffice_course_workspace"):
            back_url = reverse("backoffice_workspace_course", kwargs={"course_id": course.pk})
            if lesson:
                back_url += "?" + urlencode({"lesson": lesson.pk})
        else:
            back_url = reverse("backoffice_course_edit", kwargs={"course_id": course.pk})
    back_url = with_return(request, back_url)
    creating = not exam and request.GET.get("new") == "1" and course is not None
    if not exam and not creating:
        if request.method != "GET":
            return HttpResponseNotAllowed(["GET"])
        exams = scoped_exams.filter(course=course) if course else scoped_exams
        page = Paginator(exams.order_by("course__title", "title", "pk"), 25).get_page(request.GET.get("page"))
        for item in page:
            item.editor_url = reverse("backoffice_exam_edit", kwargs={"exam_id": item.pk})
            if lesson:
                item.editor_url += "?" + urlencode({"lesson": lesson.pk})
            item.editor_url = with_return(request, item.editor_url)
        return render(request, "backoffice/exam_list.html", {
            **_backoffice_context("exams", request.user), "exam": None, "courses": courses,
            "course": course, "lesson": lesson, "exam_page": page, "back_url": back_url,
            "new_url": with_return(request, reverse("backoffice_exams") + "?" + urlencode({**query, "new": 1})),
            "list_url": list_url,
            "query_suffix": "&" + list_url.split("?", 1)[1] if "?" in list_url else "",
        })
    if request.method not in {"GET", "POST"}:
        return HttpResponseNotAllowed(["GET", "POST"])
    workflow_urls = {}
    if exam:
        editor_url = reverse("backoffice_exam_edit", kwargs={"exam_id": exam.pk})
        workflow_urls = {
            key: with_return(request, editor_url + "?" + urlencode({**query, "view": key}))
            for key in ("check", "preview", "content")
        }
        workflow_urls["edit"] = with_return(request, editor_url + "?" + urlencode(query))
        mode = request.GET.get("view")
        action = request.POST.get("action", "")
        if mode == "content":
            from .backoffice_exam_content import exam_content_editor

            return exam_content_editor(request, exam, workflow_urls, _backoffice_context("exams", request.user))
        if mode == "preview":
            if request.method != "GET":
                return HttpResponseNotAllowed(["GET"])
            from courses.exam_attempt_v1 import exam_preview_sections

            return render(request, "backoffice/exam_preview.html", {
                "exam": exam, "course": course, "sections": exam_preview_sections(exam, request),
                "workflow_urls": workflow_urls,
            })
        if mode == "check" or action == "publish":
            status, publish_error = 200, ""
            if request.method == "POST":
                if action != "publish":
                    return HttpResponseBadRequest("Nashr amali tanlanmagan.")
                try:
                    authoring.publish_exam(
                        actor=request.user, course_id=course.pk, exam_id=exam.pk,
                        expected_revision=request.POST.get("editor_revision"),
                        confirmed=request.POST.get("confirmed") == "yes", request=request,
                    )
                except (Course.DoesNotExist, Exam.DoesNotExist):
                    raise Http404 from None
                except (AuthoringConflict, authoring.ExamInUse) as error:
                    status, publish_error = 409, " ".join(error.messages)
                except ValidationError as error:
                    status, publish_error = 400, " ".join(error.messages)
                else:
                    messages.success(request, "Imtihon nashr etildi.")
                    return redirect(workflow_urls["edit"])
                exam.refresh_from_db()
            return render(request, "backoffice/exam_readiness.html", {
                **_backoffice_context("exams", request.user), "exam": exam, "course": course,
                "workflow_urls": workflow_urls, "readiness_errors": exam_readiness_errors(exam, request=request),
                "publish_error": publish_error,
                "editor_revision": authoring.exam_revision(request.user, course, exam),
                "existing_exams": course.exams.published().exclude(pk=exam.pk).order_by("exam_type", "pk"),
            }, status=status)
        if mode:
            raise Http404
    if request.method == "POST" and request.POST.get("action") not in (None, "", "save"):
        return HttpResponseBadRequest("Imtihon amali tanilmadi.")
    section_value = request.POST.get("section_id") if request.method == "POST" else request.GET.get("section")
    section = get_object_or_404(ExamSection, pk=object_id(section_value), exam=exam) if section_value else None
    sections = list(exam.sections.order_by("order", "pk")) if exam else []
    needs_section = section is not None or not sections
    section_id = section.pk if section else None
    revision = authoring.exam_revision(request.user, course, exam, section_id)
    exam_form = ExamBackofficeForm(request.POST if request.method == "POST" else None,
                                  instance=exam, user=request.user, initial={"course": course.pk})
    exam_form.fields["course"].queryset = courses.filter(pk=course.pk)
    exam_form.fields["course"].help_text = "Kurs shu sahifa uchun tanlangan. Boshqa kurs imtihonlari uchun ro‘yxatga qayting."
    exam_form.fields["prerequisite_exam"].queryset = exam_form.fields["prerequisite_exam"].queryset.filter(course=course)
    section_form = (ExamSectionBackofficeForm(request.POST if request.method == "POST" else None,
                    instance=section, prefix="section") if needs_section else None)
    in_use = bool(exam and exam.attempts.exists())
    status, action_error = 200, ""
    if request.method == "POST":
        revision = request.POST.get("editor_revision", "")
        try:
            saved, saved_section, changed = authoring.save_exam(
                actor=request.user, course_id=course.pk, exam_id=exam.pk if exam else None,
                section_id=section_id, data=request.POST, expected_revision=revision, request=request,
            )
        except (Course.DoesNotExist, Exam.DoesNotExist, ExamSection.DoesNotExist):
            raise Http404 from None
        except authoring.ExamAuthoringInvalid as error:
            exam_form, section_form = error.exam_form, error.section_form
            status = 400
        except (AuthoringConflict, authoring.ExamInUse) as error:
            status, action_error = 409, " ".join(error.messages)
            in_use = bool(exam and exam.attempts.exists())
        except ValidationError as error:
            exam_form.add_error(None, " ".join(error.messages))
            status = 400
        else:
            messages.success(request, "Imtihon saqlandi." if changed else "Imtihon allaqachon shu holatda saqlangan.")
            saved_query = {"section": saved_section.pk} if saved_section else {}
            if lesson:
                saved_query["lesson"] = lesson.pk
            return redirect(with_return(request, reverse("backoffice_exam_edit", kwargs={"exam_id": saved.pk}) +
                            ("?" + urlencode(saved_query) if saved_query else "")))
    for item in sections:
        section_query = {"section": item.pk}
        if lesson:
            section_query["lesson"] = lesson.pk
        item.editor_url = with_return(request,
            reverse("backoffice_exam_edit", kwargs={"exam_id": exam.pk}) + "?" + urlencode(section_query))
    if request.method == "POST":
        for form in (exam_form, section_form):
            if form is not None:
                for name in form.errors:
                    field = form.fields.get(name)
                    if field and getattr(field.widget, "input_type", "") == "number":
                        # Browsers erase non-numeric values in type=number.
                        # Keep the rejected text editable while server numeric
                        # validation remains unchanged on the next submission.
                        field.widget.input_type = "text"
                        field.widget.attrs["inputmode"] = "numeric"
    return render(request, "backoffice/exam_form.html", {
        **_backoffice_context("exams", request.user), "exam": exam, "course": course,
        "section": section, "sections": sections, "section_form": section_form, "exam_form": exam_form,
        "questions_count": section.questions.count() if section else 0,
        "total_score": sum(item.max_score for item in sections),
        "total_time": sum(item.time_limit_minutes for item in sections),
        "editor_revision": revision, "in_use": in_use, "action_error": action_error,
        "list_url": list_url, "back_url": back_url, "workflow_urls": workflow_urls,
    }, status=status)


def _user_role_data(user):
    if user.is_superuser:
        return "Admin", "role-admin", "bi-shield-lock-fill"
    if user.is_staff:
        return "O'qituvchi", "role-teacher", "bi-person-video3"
    return "Talaba", "role-student", "bi-mortarboard-fill"


def _user_initials(user):
    first = (user.first_name or "").strip()
    last = (user.last_name or "").strip()
    if first:
        return f"{first[:1]}{last[:1]}".upper()
    return (user.username or user.email or "U")[:2].upper()


@login_required
@user_passes_test(_is_backoffice_user)
def backoffice_users(request):
    from core.flags import flag_enabled
    if (request.method == 'GET' and request.GET.get('role') == 'students'
            and request.GET.get('status', 'all') == 'all' and flag_enabled('backoffice_student_support')):
        # Eski havola o'quvchiga yordam ro'yxatiga o'tadi; u o'z doirasini o'zi
        # tekshiradi, ya'ni yo'naltirishning o'zi hech narsa ochmaydi.
        from urllib.parse import urlencode
        query = urlencode({key: request.GET[key] for key in ('q', 'page') if request.GET.get(key)})
        return redirect(reverse('backoffice_workspace_students') + ('?' + query if query else ''))
    # Global foydalanuvchilar ro'yxati — email, telefon, rol (DASH1.0a).
    if not has_capability(request.user, LEARNER_PII_VIEW):
        raise PermissionDenied
    User = get_user_model()
    role = request.GET.get("role", "all")
    status = request.GET.get("status", "all")
    query = request.GET.get("q", "").strip()

    users_qs = User.objects.annotate(
        course_count=Count("enrollments__cohort__course", distinct=True),
    ).order_by("-date_joined")

    if query:
        users_qs = users_qs.filter(
            Q(username__icontains=query)
            | Q(email__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(phone_number__icontains=query)
        )
    if role == "students":
        users_qs = users_qs.filter(is_staff=False, is_superuser=False)
    elif role == "teachers":
        users_qs = users_qs.filter(is_staff=True, is_superuser=False)
    elif role == "admins":
        users_qs = users_qs.filter(is_superuser=True)
    if status == "active":
        users_qs = users_qs.filter(is_active=True)
    elif status == "blocked":
        users_qs = users_qs.filter(is_active=False)

    page_obj = Paginator(users_qs, 12).get_page(request.GET.get("page"))
    user_rows = []
    user_rows_json = []
    for user in page_obj.object_list:
        role_label, role_class, role_icon = _user_role_data(user)
        status_label = "Faol" if user.is_active else "Bloklangan"
        status_class = "status-active" if user.is_active else "status-banned"
        name = user.get_full_name().strip() or user.username
        row = {
            "id": user.pk,
            "dom_id": f"user-{user.pk}",
            "name": name,
            "email": user.email or "-",
            "phone": user.phone_number or "",
            "initials": _user_initials(user),
            "role_label": role_label,
            "role_class": role_class,
            "role_icon": role_icon,
            "status_label": status_label,
            "status_class": status_class,
            "course_count": user.course_count,
            "date_joined": user.date_joined,
            "last_login": user.last_login,
        }
        user_rows.append(row)
        user_rows_json.append(
            {
                **row,
                "joined_display": timezone.localtime(user.date_joined).strftime("%d.%m.%Y"),
                "last_login_display": (
                    f"{timesince(user.last_login)} oldin" if user.last_login else "Kirmagan"
                ),
            }
        )

    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    week_start = timezone.now() - timedelta(days=7)
    context = {
        **_backoffice_context("users", request.user),
        "filters": {"q": query, "role": role, "status": status},
        "page_obj": page_obj,
        "user_rows": user_rows,
        "user_rows_json": user_rows_json,
        "user_stats": {
            "total": total_users,
            "active": active_users,
            "blocked": User.objects.filter(is_active=False).count(),
            "new_this_week": User.objects.filter(date_joined__gte=week_start).count(),
            "active_percent": round((active_users / total_users) * 100, 1) if total_users else 0,
        },
    }
    return render(request, "backoffice/users.html", context)


@login_required
@user_passes_test(_is_control_center_owner)
def backoffice_ai_control(request):
    """AI boshqaruv markazi — global limitlar, tarif siyosatlari, usage, reset/bonus."""
    from aicontrol.models import AISettings, AIPlanPolicy, AIUsageResetEvent, AIUserAllowance
    from aicontrol.service import apply_reset_event
    from messenger.models import AIResponseRun
    from subscriptions.models import Plan

    ai_settings = AISettings.load()

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "save_settings":
            ai_settings.enforcement_enabled = "enforcement_enabled" in request.POST
            ai_settings.exempt_staff = "exempt_staff" in request.POST
            ai_settings.default_5h_token_limit = _safe_int(request.POST.get("default_5h_token_limit")) or 0
            ai_settings.default_weekly_token_limit = _safe_int(request.POST.get("default_weekly_token_limit")) or 0
            ai_settings.default_model = (request.POST.get("default_model") or "").strip()[:80]
            ai_settings.default_effort = (request.POST.get("default_effort") or "").strip()[:20]
            ai_settings.updated_by = request.user
            ai_settings.save()
            messages.success(request, "AI global sozlamalari saqlandi.")
            return redirect("backoffice_ai_control")

        if action == "save_policy":
            plan = Plan.objects.filter(id=request.POST.get("plan_id")).first()
            if plan:
                AIPlanPolicy.objects.update_or_create(
                    plan=plan,
                    defaults={
                        "token_limit_5h": _safe_int(request.POST.get("token_limit_5h")) or 0,
                        "token_limit_weekly": _safe_int(request.POST.get("token_limit_weekly")) or 0,
                        "is_active": "is_active" in request.POST,
                    },
                )
                messages.success(request, f"{plan.name} tarif limiti saqlandi.")
            return redirect("backoffice_ai_control")

        if action == "apply_event":
            scope = request.POST.get("scope")
            kind = request.POST.get("kind")
            window = request.POST.get("window") or AIUsageResetEvent.WINDOW_BOTH
            event = AIUsageResetEvent(
                scope=scope,
                kind=kind,
                window=window,
                bonus_tokens=_safe_int(request.POST.get("bonus_tokens")) or 0,
                reason=(request.POST.get("reason") or "").strip()[:200],
                created_by=request.user,
            )
            if scope == AIUsageResetEvent.SCOPE_COHORT:
                event.cohort = Cohort.objects.filter(id=request.POST.get("cohort_id")).first()
            elif scope == AIUsageResetEvent.SCOPE_PLAN:
                event.plan = Plan.objects.filter(id=request.POST.get("plan_id")).first()
            event.save()
            count = apply_reset_event(event)
            verb = "Reset" if kind == AIUsageResetEvent.KIND_RESET else "Bonus"
            messages.success(request, f"{verb} qo'llandi — {count} foydalanuvchiga ta'sir qildi.")
            return redirect("backoffice_ai_control")

    # --- GET: usage overview ---
    now = timezone.now()
    week_start = now - timedelta(days=7)
    hour5 = now - timedelta(hours=5)

    week_runs = AIResponseRun.objects.filter(created_at__gte=week_start)
    tokens_week = week_runs.aggregate(t=Sum("total_tokens"))["t"] or 0
    tokens_5h = (
        AIResponseRun.objects.filter(created_at__gte=hour5).aggregate(t=Sum("total_tokens"))["t"] or 0
    )
    active_ai_users = week_runs.values("student").distinct().count()
    blocked_count = AIUserAllowance.objects.filter(is_blocked=True).count()

    top_users = list(
        week_runs.values("student__id", "student__username", "student__first_name", "student__last_name")
        .annotate(tokens=Sum("total_tokens"), runs=Count("id"))
        .order_by("-tokens")[:10]
    )

    # Tarif siyosatlari (mavjud + hali yo'q tariflar)
    policies = {p.plan_id: p for p in AIPlanPolicy.objects.select_related("plan")}
    plan_rows = []
    for plan in Plan.objects.order_by("order", "price"):
        policy = policies.get(plan.id)
        plan_rows.append({"plan": plan, "policy": policy})

    context = {
        **_backoffice_context("ai_control", request.user),
        "ai_settings": ai_settings,
        "plan_rows": plan_rows,
        "cohorts": Cohort.objects.select_related("course").order_by("-start_date")[:100],
        "all_plans": Plan.objects.order_by("order", "price"),
        "usage": {
            "tokens_week": tokens_week,
            "tokens_5h": tokens_5h,
            "active_users": active_ai_users,
            "blocked": blocked_count,
        },
        "top_users": top_users,
        "recent_events": AIUsageResetEvent.objects.select_related("cohort", "plan", "created_by")[:8],
    }
    return render(request, "backoffice/ai_control.html", context)


def csrf_failure(request, reason=""):
    """CSRF rad etilganda o'zbekcha, texnik tafsilotsiz sahifa (PUB1.4b).

    Django'ning inglizcha DEBUG sahifasi o'rniga: nima bo'lganini va qanday
    davom etishni aytadi. Sabab (`reason`) foydalanuvchiga ko'rsatilmaydi.
    """
    return system_states.render_state(
        "csrf_failure.html", status=403, state="csrf", context={"retry_url": request.get_full_path()}
    )
