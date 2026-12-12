"""Post-migration admission and per-instance leases. No DB activity at import."""
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import uuid
from datetime import timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EPOCHS = {"membership": 1, "schema": 2, "writer": 0, "event": 0}
ROLES = {"web", "worker", "beat", "telegram", "events", "bot"}
LEASE_SECONDS = 90


class Incompatible(RuntimeError):
    pass


def manifest():
    raw = (ROOT / "deploy/messenger-runtime-epochs.json").read_text(encoding="utf8").encode()
    if json.loads(raw) != EPOCHS:
        raise Incompatible("Messenger release manifest mismatch")
    return hashlib.sha256(raw).hexdigest()


def verify_release():
    from django.conf import settings
    sha = os.environ.get("SOURCE_VERSION", "")
    if settings.IS_LOCAL:
        return sha or "local"
    if (not re.fullmatch("[a-f0-9]{40}", sha)
            or os.environ.get("AZURELMS_IMAGE_REVISION") != sha):
        raise Incompatible("Messenger image identity mismatch")
    return sha


def ready():
    from .models import MessengerEventTransportRoute, MessengerCutoverReceipt
    try:
        manifest()
        route = MessengerEventTransportRoute.objects.filter(pk=1).first()
        gate = MessengerCutoverReceipt.objects.order_by("-generation").first()
        if not gate:
            return not route or (route.mode == "compatibility" and route.generation == 1)
        if not route or route.generation != gate.generation or route.mode != gate.mode:
            return False
        return all(EPOCHS[key] >= getattr(gate, f"min_{key}_epoch") for key in EPOCHS)
    except Exception:
        return False


def heartbeat(role, instance):
    from django.utils import timezone
    from .models import MessengerRuntimeInstanceLease
    if role not in ROLES or not ready():
        raise Incompatible("Messenger schema or runtime incompatible")
    values = {f"supported_{key}_epoch": value for key, value in EPOCHS.items()}
    MessengerRuntimeInstanceLease.objects.update_or_create(
        role=role, instance_id=instance,
        defaults=dict(release_sha=verify_release(), manifest_hash=manifest(),
                      lease_expires_at=timezone.now() + timedelta(seconds=LEASE_SECONDS), **values),
    )


def role_for(argv):
    if argv[0] == "daphne":
        return "web"
    if argv[0] == "celery" and len(argv) >= 4:
        return {"worker": "worker", "beat": "beat"}.get(argv[3])
    if argv[:2] == ["python", "manage.py"] and len(argv) >= 3:
        return {"telegram_outbox": "telegram", "messenger_event_outbox": "events", "runbot": "bot"}.get(argv[2])
    return None


def run(argv):
    role = role_for(argv)
    if not role:
        os.execvp(argv[0], argv)
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
    import django
    django.setup()
    from django.db import connections
    instance = uuid.uuid4()
    heartbeat(role, instance)
    connections.close_all()
    process = subprocess.Popen(argv)
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, lambda signum, frame: process.send_signal(signum))
    try:
        while True:
            try:
                return process.wait(timeout=25)
            except subprocess.TimeoutExpired:
                heartbeat(role, instance)
                connections.close_all()
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
