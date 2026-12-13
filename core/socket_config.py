"""Origin syntax shared by settings validation and the ASGI handshake."""
import re
from ipaddress import IPv6Address
from urllib.parse import urlparse

from django.core.exceptions import ImproperlyConfigured

_LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
_SITE = re.compile(
    rf"https?://(?:{_LABEL}(?:\.{_LABEL})*|\[[0-9a-f:.]+\])(?::[0-9]{{1,5}})?",
    re.ASCII | re.IGNORECASE,
)


def parse_origin(value):
    if not isinstance(value, str) or len(value) > 270 or not _SITE.fullmatch(value):
        return None
    try:
        origin = urlparse(value)
        if origin.port == 0 or len(origin.hostname) > 253:
            return None
        if "[" in origin.netloc:
            IPv6Address(origin.hostname)
        return origin
    except ValueError:
        return None


def checked_origins(values):
    if not values or any(parse_origin(value) is None for value in values):
        raise ImproperlyConfigured("WEBSOCKET_ALLOWED_ORIGINS: invalid_origin")
    return tuple(values)
