"""Bounded, versioned Messenger input. Never echo untrusted values in errors."""
import json
import re
import unicodedata
from uuid import UUID

COMMAND_BYTES = 65536
MAX_PK = 2**63 - 1
LEGACY_FIELDS = {"message", "client_message_id", "context_lesson_id", "ai_skill"}


class CommandError(ValueError):
    def __init__(self, code="invalid_command"):
        self.code = code
        super().__init__(code)


def _object(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise CommandError()
    return data


def decode_object(raw):
    try:
        size = len(raw.encode()) if isinstance(raw, str) else len(raw)
        if size > COMMAND_BYTES:
            raise CommandError("message_too_large")
        data = json.loads(raw, object_pairs_hook=_object)
    except CommandError:
        raise
    except (ValueError, TypeError, RecursionError):
        raise CommandError() from None
    if not isinstance(data, dict):
        raise CommandError()
    return data


def message_text(value):
    if not isinstance(value, str) or not value.strip() or "\x00" in value:
        raise CommandError()
    try:
        if len(value) > 4000 or len(value.encode()) > 16384:
            raise CommandError("message_too_large")
    except UnicodeError:
        raise CommandError() from None
    text = unicodedata.normalize("NFC", value.replace("\r\n", "\n").strip())
    if len(text) > 4000:
        raise CommandError("message_too_large")
    return text


def positive_id(value):
    if isinstance(value, str) and re.fullmatch(r"[1-9][0-9]{0,18}", value):
        value = int(value)
    if type(value) is not int or not 0 < value <= MAX_PK:
        raise CommandError()
    return value


def _uuid(value):
    if not isinstance(value, str) or len(value) != 36:
        raise CommandError()
    try:
        parsed = UUID(value)
    except ValueError:
        raise CommandError() from None
    if str(parsed) != value or not parsed.int:
        raise CommandError()
    return value


def client_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9_.:-]{1,80}", value):
        raise CommandError()
    if value.startswith("legacy:"):
        raise CommandError()
    return value


def _send(payload):
    slug = payload.get("ai_skill", "auto")
    if not isinstance(slug, str) or not re.fullmatch("[a-zA-Z0-9_-]{1,80}", slug):
        raise CommandError()
    return {
        "action": "message",
        "message": message_text(payload.get("message")),
        "client_message_id": client_id(payload.get("client_message_id")),
        "context_lesson_id": positive_id(payload["context_lesson_id"]) if "context_lesson_id" in payload else None,
        "ai_skill": None if slug == "auto" else slug,
    }


def parse_command(raw):
    data = decode_object(raw)
    if "v" in data:
        if type(data["v"]) is not int or data["v"] != 2:
            raise CommandError("unsupported_version")
        if set(data) != {"v", "type", "request_id", "operation_id", "room_id", "payload"}:
            raise CommandError()
        payload = data["payload"]
        if data["type"] != "message.send" or not isinstance(payload, dict):
            raise CommandError()
        if payload.keys() - {"text", "client_message_id", "context_lesson_id", "ai_skill"}:
            raise CommandError()
        _uuid(payload.get("client_message_id"))
        return {
            **_send({**payload, "message": payload.get("text")}),
            "v": 2,
            **{name: _uuid(data[name]) for name in ("request_id", "operation_id", "room_id")},
        }

    action = data.get("action", "message")
    if action == "ping" and len(data) == 1:
        return data
    if action == "retry_ai_response" and set(data) == {"action", "user_message_id"}:
        return {"action": action, "user_message_id": positive_id(data["user_message_id"])}
    allowed = LEGACY_FIELDS
    if "action" in data:
        allowed = allowed | {"action", "sender_id"}
        if "sender_id" in data:
            positive_id(data["sender_id"])  # old V1 hint, never identity
    if action != "message" or data.keys() - allowed:
        raise CommandError()
    return _send(data)
