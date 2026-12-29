"""Bosh sahifa bloklari muharririning HTTP adapteri. Qoida va yozuv — `frontend/home_service.py`."""
from functools import wraps
import json

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, RequestDataTooBig
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import NoReverseMatch, reverse
from django.utils.cache import patch_cache_control
from django.views.decorators.http import require_GET, require_POST

from core.backoffice_workspace import _nav
from core.flags import flag_enabled
from frontend import home_blocks, home_page
from frontend import home_service as service

MAX_BODY = 200_000

COMMANDS = {
    "save": (service.save_draft, {"value", "revision"}),
    "discard": (service.discard_draft, {"revision"}),
    "restore": (service.restore_version, {"number", "revision"}),
    "publish": (service.publish, {"revision", "reason", "confirmed"}),
}


def _private(response):
    patch_cache_control(response, private=True, no_store=True)
    return response


def _error(code, message, status=400, details=None):
    return _private(JsonResponse({"error": {"code": code, "message": message, "details": details}}, status=status))


def _is_owner(user):
    return user.is_authenticated and get_user_model().objects.filter(
        pk=user.pk, is_active=True, is_superuser=True).exists()


def owner_api(view):
    """JSON yo'llar: login sahifasiga redirect o'rniga tushunarli JSON xato."""
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not _is_owner(request.user):
            return _error("forbidden", "Bu amal faqat platforma egasi uchun. Hisobingizga qayta kiring.", 403)
        try:
            return _private(view(request, *args, **kwargs))
        except service.HomePageError as error:
            return _error(error.code, error.message, error.status, error.details)
    return wrapped


def _source_url(route):
    try:
        return reverse(route)
    except NoReverseMatch:  # Django admin o'chirilgan muhit: izoh qoladi, havola chiqmaydi
        return None


def _catalog():
    blocks = []
    for block in home_blocks.CATALOG:
        source = block["source"]
        blocks.append({**block, "source": source and {**source, "url": _source_url(source["route"])}})
    return {"blocks": blocks, "tones": home_blocks.TONES, "links": home_blocks.LINKS, "seo": home_blocks.SEO_FIELDS,
            "max_blocks": home_blocks.MAX_BLOCKS}


@login_required
@require_GET
def studio(request):
    if not _is_owner(request.user):
        raise PermissionDenied
    return _private(render(request, "backoffice/workspace/home_page.html", {
        "home_catalog": _catalog(), "home_state": service.read_state(request.user),
        "home_live": flag_enabled(home_page.FLAG), "workspace_nav": _nav(request, "design"),
        "frontend_v1_title": "Bosh sahifa bloklari", "page_title": "Bosh sahifa bloklari",
    }))


def _pairs(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate")
    return result


@require_POST
@owner_api
def command(request):
    if request.content_type != "application/json":
        return _error("invalid_request", "So‘rov JSON shaklida bo‘lishi kerak.")
    try:
        if len(request.body) > MAX_BODY:
            return _error("too_large", "Sahifa mazmuni juda katta.", 413)
        data = json.loads(request.body.decode("utf-8"), object_pairs_hook=_pairs)
        if type(data) is not dict or set(data) != {"command", "payload"}:
            raise ValueError
        handler, fields = COMMANDS[data["command"]]
        payload = data["payload"]
        if type(payload) is not dict or set(payload) != fields:
            raise ValueError
    except RequestDataTooBig:
        return _error("too_large", "Sahifa mazmuni juda katta.", 413)
    except (ValueError, KeyError, TypeError, RecursionError):
        return _error("invalid_request", "So‘rov yaroqsiz. Hech narsa saqlanmadi.")
    if data["command"] == "publish":
        payload = {**payload, "request": request}
    return JsonResponse(handler(request.user, **payload))


@require_POST
@owner_api
def image(request):
    return JsonResponse(service.add_image(request.user, request.FILES.get("image"), request.POST.get("alt", ""),
                                          request=request), status=201)


@require_GET
@owner_api
def preview(request):
    """Qoralama yoki tarixdagi nashr — saytdagi bilan bitta shablondan, mehmon ko'zi bilan."""
    number = request.GET.get("version")
    if number is None:
        value = service.read_draft(request.user)
    elif number.isascii() and number.isdecimal() and len(number) < 19:
        value = service.read_version(request.user, int(number))
    else:
        return _error("not_found", "Tarixdagi nashr topilmadi.", 404)
    return home_page.render_home(request, value, preview=True)
