from django.conf import settings
from django.db import DatabaseError
from django.http import HttpResponseForbidden
from django.shortcuts import redirect
from django.urls import Resolver404, resolve

from core.csp_policy import TELEGRAM_FRAME_ANCESTORS

from .miniapp import MINIAPP_ENTRY, MINIAPP_PAGES
from .miniapp_security import SESSION_MARKER, assure_session

CSP_MIDDLEWARE = "csp.middleware.CSPMiddleware"


class TelegramMiniAppFrameMiddleware:
    """Check every marked session and permit framing only on the native pages."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if SESSION_MARKER in request.session:
            try:
                route = resolve(request.path_info).view_name
            except Resolver404:
                route = None
            try:
                valid = assure_session(request, exact_miniapp_route=route in MINIAPP_PAGES)
            except DatabaseError:
                request.session.flush()
                valid = False
            if not valid:
                if route in MINIAPP_PAGES or route == MINIAPP_ENTRY:
                    return redirect(MINIAPP_ENTRY)
                return HttpResponseForbidden("Mini App sessiyasi yakunlandi. Botdan qayta kiring.")

        response = self.get_response(request)
        route = getattr(request.resolver_match, "view_name", None)
        frameable = route == MINIAPP_ENTRY or (route in MINIAPP_PAGES and SESSION_MARKER in request.session)
        if not frameable or response.status_code != 200:
            return response

        response.headers.pop("X-Frame-Options", None)
        response._csp_replace = {**getattr(response, "_csp_replace", {}),
                                 "frame-ancestors": list(TELEGRAM_FRAME_ANCESTORS)}
        if CSP_MIDDLEWARE not in settings.MIDDLEWARE:
            response.headers.setdefault(
                "Content-Security-Policy", "frame-ancestors " + " ".join(TELEGRAM_FRAME_ANCESTORS),
            )
        return response
