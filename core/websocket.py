import logging

from channels.security.websocket import OriginValidator, WebsocketDenier

from .socket_config import checked_origins, parse_origin

logger = logging.getLogger("core.websocket")


class BodyFreeOriginValidator(OriginValidator):
    """Reject ambiguous headers before the cookie/session stack."""

    def __init__(self, application, allowed_origins):
        super().__init__(application, checked_origins(allowed_origins))

    async def __call__(self, scope, receive, send):
        values = [value for key, value in scope.get("headers", []) if key.lower() == b"origin"]
        if not values:
            reason = "missing"
        elif values == [b"null"]:
            reason = "null"
        else:
            parsed = parse_origin(values[0].decode("latin1")) if len(values) == 1 else None
            if parsed and self.valid_origin(parsed):
                return await self.application(scope, receive, send)
            reason = "not_allowed" if parsed else "malformed"
        logger.warning("websocket.origin_denied %s", reason, extra={"reason": reason})
        return await WebsocketDenier()(scope, receive, send)
