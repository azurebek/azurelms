"""Browser binding, atomic assertion consumption and session assurance."""

from datetime import UTC, datetime, timedelta
from hashlib import sha256
from secrets import token_urlsafe

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac

from core.backoffice_capabilities import GLOBAL_CAPABILITIES
from core.flags import flag_enabled

from .models import MiniAppLaunch


FLAG = "telegram_miniapp_launch"
SESSION_MARKER = "telegram_miniapp"
CHALLENGE_KEY = "miniapp_challenge"
CHALLENGE_SECONDS = 900
REPLAY_RETENTION_SECONDS = 960
TOUCH_INTERVAL_SECONDS = 30

# The hard bounds also apply to runtime configuration and environment fallback.
POLICY_BOUNDS = {
    "miniapp_init_ttl_seconds": (60, 900, 300),
    "miniapp_future_skew_seconds": (0, 60, 30),
    "miniapp_account_rate_per_minute": (1, 10, 5),
    "miniapp_absolute_seconds": (900, 28800, 7200),
    "miniapp_idle_seconds": (300, 3600, 900),
}


def policy_values(row=None, *, normalize=True):
    if row is None:
        from core.models import OperationalSettings
        row = OperationalSettings.objects.filter(pk=1).only(*POLICY_BOUNDS).first()
    result = {}
    for field, (minimum, maximum, default) in POLICY_BOUNDS.items():
        configured = getattr(row, field, None)
        if configured is None:
            configured = getattr(settings, field.upper(), None)
        try:
            result[field] = max(minimum, min(int(configured), maximum))
        except (TypeError, ValueError):
            result[field] = default
    if normalize:
        result["miniapp_idle_seconds"] = min(result["miniapp_idle_seconds"], result["miniapp_absolute_seconds"] - 1)
    return result


def _digest(kind, value):
    return salted_hmac(f"azurelms.miniapp.{kind}", str(value), algorithm="sha256").hexdigest()


def linked_learner(user):
    return bool(
        user and user.is_active and user.telegram_id and not user.is_staff and not user.is_superuser
        and not any(user.has_perm(f"core.{capability}") for capability in GLOBAL_CAPABILITIES)
    )


def issue_challenge(session, destination, *, now=None):
    now = now or timezone.now()
    nonce = token_urlsafe(32)
    session[CHALLENGE_KEY] = {"nonce": nonce, "destination": destination, "at": now.timestamp()}
    return nonce


def bound_destination(session, nonce, *, now=None):
    now = now or timezone.now()
    challenge = session.get(CHALLENGE_KEY)
    if not session.session_key or not isinstance(challenge, dict) or not isinstance(nonce, str):
        return None
    if not 0 <= now.timestamp() - challenge["at"] <= CHALLENGE_SECONDS:
        return None
    return challenge["destination"] if constant_time_compare(challenge["nonce"], nonce) else None


def consume_launch(request, validated, nonce, destination, policy, *, now=None):
    now = now or timezone.now()
    telegram_id = validated["user"]["id"]
    actor_digest = _digest("actor", telegram_id)
    assertion_digest = sha256(validated["digest"].encode("ascii")).hexdigest()
    try:
        with transaction.atomic():
            user = get_user_model().objects.select_for_update(no_key=True).filter(telegram_id=telegram_id).first()
            if not user or not user.is_active:
                return None, "unlinked"
            if not linked_learner(user) or (request.user.is_authenticated and user.pk != request.user.pk):
                return None, "denied"
            recent = MiniAppLaunch.objects.filter(actor_digest=actor_digest, consumed_at__gte=now - timedelta(minutes=1))
            if recent.count() >= policy["miniapp_account_rate_per_minute"]:
                return None, "throttled"
            MiniAppLaunch.objects.create(
                digest=assertion_digest,
                challenge_digest=_digest("challenge", nonce),
                session_digest=_digest("session", request.session.session_key),
                actor_digest=actor_digest,
                destination=destination,
                expires_at=now + timedelta(seconds=REPLAY_RETENTION_SECONDS),
            )
    except IntegrityError:
        return None, "replayed"
    return user, ""


def purge_expired_launches(*, now=None, limit=500):
    cutoff = now or timezone.now()
    keys = list(MiniAppLaunch.objects.filter(expires_at__lte=cutoff).order_by("expires_at", "pk")
                .values_list("pk", flat=True)[:limit])
    removed, _ = MiniAppLaunch.objects.filter(pk__in=keys, expires_at__lte=cutoff).delete()
    return removed


def start_session(session, user, policy, *, now=None):
    now = (now or timezone.now()).timestamp()
    session.pop(CHALLENGE_KEY, None)
    state = {
        "actor": user.pk, "telegram_id": user.telegram_id,
        "issued_at": now, "last_seen": now,
        "absolute_deadline": now + policy["miniapp_absolute_seconds"],
        "idle_seconds": policy["miniapp_idle_seconds"],
    }
    _save_state(session, state)


def clear_for_web_login(session):
    session.pop(CHALLENGE_KEY, None)
    if session.pop(SESSION_MARKER, None) is not None:
        session.cycle_key()
        session.set_expiry(None)


def _save_state(session, state):
    session[SESSION_MARKER] = state
    deadline = min(state["absolute_deadline"], state["last_seen"] + state["idle_seconds"])
    session.set_expiry(datetime.fromtimestamp(deadline, tz=UTC))


def assure_session(request, *, exact_miniapp_route, now=None):
    state = request.session.get(SESSION_MARKER)
    if state is None:
        return True
    now = (now or timezone.now()).timestamp()
    user = request.user
    times_present = isinstance(state, dict) and all(
        isinstance(state.get(field), (int, float))
        for field in ("issued_at", "absolute_deadline", "last_seen", "idle_seconds")
    )
    if not (
        times_present and flag_enabled(FLAG) and user.is_authenticated and linked_learner(user)
        and user.pk == state.get("actor") and user.telegram_id == state.get("telegram_id")
        and state["issued_at"] <= now < state["absolute_deadline"]
        and now < state["last_seen"] + state["idle_seconds"]
    ):
        request.session.flush()
        return False
    if exact_miniapp_route and request.method == "GET" and now - state["last_seen"] >= TOUCH_INTERVAL_SECONDS:
        _save_state(request.session, {**state, "last_seen": now})
    return True
