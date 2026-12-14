"""Telegram Mini App (WebApp) initData validatsiyasi (F5).

Telegram webview sahifaga imzolangan `initData` qatorini beradi:
key=value juftliklar + `hash` (HMAC-SHA256, kalit = HMAC("WebAppData", bot_token)).
Rasmiy spets: https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app

Bu modul sof funksiya — tarmoqsiz, to'liq testlanadi.
"""

import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl, urlencode, urlsplit

from django.urls import Resolver404, resolve, reverse

DEFAULT_MAX_AGE_SECONDS = 300
MAX_BODY_BYTES = 16 * 1024
MINIAPP_ENTRY = "bot:miniapp_entry"
MINIAPP_HOME = "bot:miniapp_home"
MINIAPP_PAGES = frozenset({
    MINIAPP_HOME, "bot:miniapp_courses", "bot:miniapp_ai", "bot:miniapp_profile",
})
WEB_DESTINATIONS = frozenset({
    "dashboard", "courses", "course_detail", "course_study", "lesson_detail", "my_courses",
    "profile", "settings", "subscriptions", "notifications", "attendance_calendar", "leaderboard",
    "certificates", "help_center", "exam_center", "exam_detail", "ai_memory", "cohorts:checkout",
    "messenger:ai", "messenger:ai_room", "messenger:group", "messenger:tutor",
    "classbook:live_home", "classbook:live_session",
})


def build_data_check_string(pairs):
    return "\n".join(f"{key}={value}" for key, value in sorted(pairs.items()))


def compute_init_data_hash(pairs, bot_token):
    secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    return hmac.new(
        secret_key, build_data_check_string(pairs).encode(), hashlib.sha256
    ).hexdigest()


def validate_init_data(init_data, bot_token, *, max_age_seconds=DEFAULT_MAX_AGE_SECONDS, future_skew=30, now=None):
    """initData imzosi va muddatini tekshiradi.

    Muvaffaqiyatda {"user": {...}|None, "auth_date": int} qaytaradi, aks holda None.
    """
    if not isinstance(init_data, str) or not init_data or len(init_data) > MAX_BODY_BYTES or not bot_token:
        return None
    try:
        parsed = parse_qsl(init_data, keep_blank_values=True, strict_parsing=True, errors="strict", max_num_fields=32)
    except ValueError:
        return None
    pairs = dict(parsed)
    if len(pairs) != len(parsed):
        return None

    received_hash = pairs.pop("hash", "")
    if len(received_hash) != 64 or not received_hash.isascii():
        return None

    expected_hash = compute_init_data_hash(pairs, bot_token)
    if not hmac.compare_digest(expected_hash, received_hash):
        return None

    try:
        auth_date = int(pairs.get("auth_date", "0") or 0)
    except ValueError:
        return None
    now = now if now is not None else time.time()
    if auth_date <= 0 or not -future_skew <= now - auth_date <= max_age_seconds:
        return None

    user = None
    if pairs.get("user"):
        try:
            user = json.loads(pairs["user"])
        except (TypeError, ValueError):
            user = None

    if not isinstance(user, dict) or type(user.get("id")) is not int or not 0 < user["id"] < 2**63:
        return None
    return {"user": user, "auth_date": auth_date, "digest": expected_hash}


def resolve_destination(raw):
    """Regenerate only known routes and their numeric navigation parameters."""
    if not isinstance(raw, str) or not raw.startswith("/") or len(raw) > 1024:
        return None
    if raw.startswith("//") or "\\" in raw or any(ord(char) < 32 for char in raw):
        return None
    try:
        parts = urlsplit(raw)
        match = resolve(parts.path)
        query = parse_qsl(parts.query, max_num_fields=12)
    except (Resolver404, ValueError):
        return None
    name = match.view_name
    if name not in MINIAPP_PAGES | WEB_DESTINATIONS:
        return None
    path = reverse(name, kwargs=match.kwargs)
    allowed = {"cohort", "plan_id", "page"} if name in WEB_DESTINATIONS else set()
    params = {key: value for key, value in query if key in allowed and value.isascii() and value.isdecimal()
              and 1 <= len(value) <= 12 and int(value) > 0}
    fragment = parts.fragment
    suffix = "#" + fragment if name == "notifications" and fragment.startswith("notice-") and fragment[7:].isdigit() else ""
    return name, path + (("?" + urlencode(params)) if params else "") + suffix


def safe_next_path(raw_next):
    destination = resolve_destination(raw_next)
    return destination[1] if destination else reverse(MINIAPP_HOME)


def launch_destination(path):
    name, url = resolve_destination(path) or (MINIAPP_HOME, reverse(MINIAPP_HOME))
    if name in MINIAPP_PAGES:
        return url
    return reverse(MINIAPP_HOME) + "?" + urlencode({"target": url})
