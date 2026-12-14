import json

from aiogram import types
from asgiref.sync import async_to_sync
from django.conf import settings
from django.contrib.auth import login
from django.db import DatabaseError
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.db.models import Count, F, Max
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_safe
from django.utils.crypto import constant_time_compare

from core.flags import flag_enabled
from core.frontend_v1 import PLATFORM_CALM_FLAG, calm_template_names

from .aiogram_app import get_bot, get_dispatcher
from . import miniapp_security
from .miniapp import MAX_BODY_BYTES, WEB_DESTINATIONS, launch_destination, resolve_destination, safe_next_path, validate_init_data


@csrf_exempt
def telegram_webhook(request):
    """
    Webhook endpoint for Telegram bot.
    """
    # Simple security check
    if request.headers.get('content-type') != 'application/json':
        return HttpResponseForbidden()

    # Validate the secret token
    secret_token = request.headers.get('X-Telegram-Bot-Api-Secret-Token')
    expected_token = (getattr(settings, 'TELEGRAM_WEBHOOK_SECRET', '') or '').strip()

    # Localda webhook test qilinsa, flag orqali vaqtinchalik yumshatish mumkin.
    allow_insecure_local = (
        getattr(settings, "APP_ENV", "production") == "local"
        and getattr(settings, "TELEGRAM_ALLOW_INSECURE_LOCAL_WEBHOOK", False)
    )
    if allow_insecure_local and not secret_token:
        pass  # faqat lokal test rejimida secret talab qilinmaydi
    elif not expected_token:
        # Secret sozlanmagan — fail-closed. Known-default bilan ochiq qolmaydi.
        print("Webhook rad etildi: TELEGRAM_WEBHOOK_SECRET sozlanmagan.")
        return HttpResponseForbidden()
    elif not secret_token or not constant_time_compare(secret_token, expected_token):
        # Kelgan tokenni logga yozmaymiz — hujumchi qiymati logga tushmasin.
        print("Webhook rad etildi: secret token mos kelmadi.")
        return HttpResponseForbidden()

    try:
        update_dict = json.loads(request.body.decode('utf-8'))
        update = types.Update(**update_dict)

        async def process_update():
            await get_dispatcher().feed_update(get_bot(), update)

        async_to_sync(process_update)()

        return JsonResponse({"status": "ok"})
    except Exception as e:
        print(f"Error processing update: {e}")
        return JsonResponse({"error": "Internal server error"}, status=500)


@require_safe
@ensure_csrf_cookie
def miniapp_entry(request):
    next_path = safe_next_path(request.GET.get("next"))
    calm_enabled = flag_enabled(PLATFORM_CALM_FLAG)
    if getattr(settings, "IS_LOCAL", False) and request.GET.get("preview") == "1":
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        return redirect(launch_destination(next_path))
    if miniapp_security.SESSION_MARKER in request.session:
        return redirect(launch_destination(next_path))

    enabled = flag_enabled(miniapp_security.FLAG)
    nonce = miniapp_security.issue_challenge(request.session, next_path) if enabled and request.method == "GET" else ""
    return render(
        request,
        calm_template_names("bot/miniapp_entry.html", enabled=calm_enabled),
        {"next_path": next_path, "platform_calm_v1": calm_enabled, "miniapp_nonce": nonce,
         "miniapp_launch_enabled": enabled},
        status=200 if enabled else 503,
    )


def _miniapp_context(request, active_tab, *, calm_enabled=None, handoff=""):
    """Mini App sahifalari ulashadigan mobil kontekst."""
    from users.views import build_student_enrollments

    if calm_enabled is None:
        calm_enabled = flag_enabled(PLATFORM_CALM_FLAG)
    enrollments = build_student_enrollments(request.user)
    active_enrollments = [
        item for item in enrollments if item.dashboard_effective_status == "active"
    ]
    return {
        "active_tab": active_tab,
        "enrollments": enrollments,
        "active_enrollments": active_enrollments,
        "primary_enrollment": active_enrollments[0] if active_enrollments else None,
        "is_local_preview": getattr(settings, "IS_LOCAL", False),
        "platform_calm_v1": calm_enabled,
        "miniapp_handoff_url": handoff,
    }


def _render_miniapp(request, legacy_template, context):
    """Flag ON'da yagona CALM shell, OFF'da ayni eski maxsus sahifa."""
    template = (
        "frontend_v1/calm/bot/miniapp_home.html"
        if context["platform_calm_v1"]
        else legacy_template
    )
    return render(request, template, context)


@login_required
@require_safe
def miniapp_home(request):
    """Telegram WebView uchun ixcham platforma markazi."""
    calm_enabled = flag_enabled(PLATFORM_CALM_FLAG)
    destination = resolve_destination(request.GET.get("target"))
    handoff = destination[1] if destination and destination[0] in WEB_DESTINATIONS else ""
    return _render_miniapp(
        request,
        "bot/miniapp_home.html",
        _miniapp_context(request, "home", calm_enabled=calm_enabled, handoff=handoff),
    )


@login_required
@require_safe
def miniapp_courses(request):
    """Mini App ichidagi kurslar va o'qishni davom ettirish sahifasi."""
    calm_enabled = flag_enabled(PLATFORM_CALM_FLAG)
    return _render_miniapp(
        request,
        "bot/miniapp_courses.html",
        _miniapp_context(
            request,
            "courses",
            calm_enabled=calm_enabled,
        ),
    )


@login_required
@require_safe
def miniapp_ai(request):
    """Azure AI uchun Mini App markazi va so'nggi suhbatlar."""
    calm_enabled = flag_enabled(PLATFORM_CALM_FLAG)
    context = _miniapp_context(
        request,
        "ai",
        calm_enabled=calm_enabled,
    )
    context["ai_rooms"] = list(
        request.user.chat_rooms.filter(room_type="ai")
        .annotate(message_count=Count("messages"), last_message_at=Max("messages__created_at"))
        .order_by(F("last_message_at").desc(nulls_last=True), "-created_at")[:4]
    )
    return _render_miniapp(request, "bot/miniapp_ai.html", context)


@login_required
@require_safe
def miniapp_profile(request):
    """Mini App uchun profil, AI sozlamalari va tezkor havolalar."""
    calm_enabled = flag_enabled(PLATFORM_CALM_FLAG)
    context = _miniapp_context(
        request,
        "profile",
        calm_enabled=calm_enabled,
    )
    onboarding = getattr(request.user, "onboarding", None)
    context.update(
        {
            "level_label": (
                onboarding.get_current_level_display()
                if onboarding and onboarding.current_level
                else "Daraja belgilanmagan"
            ),
            "ai_tone_label": request.user.get_ai_tone_display(),
            "ai_model_label": request.user.get_ai_model_display(),
        }
    )
    return _render_miniapp(request, "bot/miniapp_profile.html", context)


def _launch_error(code, message, status):
    return JsonResponse({"status": "error", "code": code, "message": message}, status=status)


def miniapp_auth(request):
    """Consume one signed assertion before granting a browser session."""
    if request.method != "POST":
        return _launch_error("method", "POST kerak.", 405)
    if not flag_enabled(miniapp_security.FLAG):
        return _launch_error("disabled", "Telegram orqali kirish vaqtincha yopilgan.", 503)
    if request.content_type != "application/json":
        return _launch_error("content_type", "JSON so‘rovi kutilmoqda.", 415)
    try:
        length = int(request.META.get("CONTENT_LENGTH") or 0)
        if length < 0:
            raise ValueError
        if length > MAX_BODY_BYTES:
            return _launch_error("size", "Kirish so‘rovi juda katta.", 413)
        raw = request.read(MAX_BODY_BYTES + 1)
        if len(raw) > MAX_BODY_BYTES:
            return _launch_error("size", "Kirish so‘rovi juda katta.", 413)
        payload = json.loads(raw.decode("utf-8"))
    except (ValueError, OSError, RecursionError):
        return _launch_error("invalid", "Kirish so‘rovi o‘qilmadi.", 400)
    if not isinstance(payload, dict) or set(payload) != {"init_data", "nonce"} or not all(
        isinstance(value, str) for value in payload.values()
    ):
        return _launch_error("invalid", "Botdan Mini App’ni qayta oching.", 400)

    from users.auth_abuse import apply_throttle_headers, consume_miniapp_attempt

    decision = consume_miniapp_attempt(request)
    if not decision.allowed:
        return apply_throttle_headers(_launch_error("throttled", decision.message, 429), decision)
    nonce = payload["nonce"]
    destination = miniapp_security.bound_destination(request.session, nonce)
    if not destination:
        return _launch_error("challenge", "Kirish tasdig‘i eskirgan. Botdan qayta oching.", 403)

    try:
        policy = miniapp_security.policy_values()
        token = (getattr(settings, "TELEGRAM_BOT_TOKEN", "") or "").strip()
        validated = validate_init_data(
            payload["init_data"], token if token != "YOUR_BOT_TOKEN_HERE" else "",
            max_age_seconds=policy["miniapp_init_ttl_seconds"],
            future_skew=policy["miniapp_future_skew_seconds"],
        )
        if not validated:
            return _launch_error("invalid", "Telegram ma’lumoti tasdiqlanmadi. Botdan qayta oching.", 403)
        user, failure = miniapp_security.consume_launch(request, validated, nonce, destination, policy)
    except DatabaseError:
        return _launch_error("unavailable", "Kirish vaqtincha ishlamayapti. Botdan qayta oching.", 503)
    if failure == "unlinked":
        return _launch_error(failure, "Faol hisob topilmadi. Telegram botida /start ni bosing.", 404)
    if failure == "throttled":
        response = _launch_error(failure, "Bir daqiqadan so‘ng qayta urinib ko‘ring.", 429)
        response["Retry-After"] = "60"
        return response
    if failure:
        return _launch_error(failure, "Kirish tasdiqlanmadi. Botdan yangi Mini App oynasini oching.", 403)

    if request.user.is_authenticated:
        request.session.cycle_key()
    login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    miniapp_security.start_session(request.session, user, policy)
    return JsonResponse({"status": "success", "redirect": launch_destination(destination)})
