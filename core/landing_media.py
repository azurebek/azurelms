from csp.decorators import csp_update
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.crypto import constant_time_compare
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from core.access import is_control_center_owner
from frontend.models import LandingPage, LandingRevision
from .landing_media_service import MAX_VIDEO_MB, MEDIA_FIELDS, TRANSPARENCY, MediaForm, digest, media_snapshot, save_media


@login_required
@user_passes_test(is_control_center_owner)
@require_http_methods(["GET", "POST"])
@never_cache
@csp_update({"img-src": ["blob:"], "media-src": ["blob:"]})
def landing_media(request):
    page = LandingPage.current()
    background = request.GET.get("target") == "background"
    target = "background" if background else "media"
    before = media_snapshot(page, target)
    image_field, video_field = MEDIA_FIELDS[target]
    has_background = bool(page.hero_background_video or page.hero_background_image)
    base = digest(request.user, before)
    revisions = list(LandingRevision.objects.filter(kind=target).order_by("-pk")[:12])
    data = request.POST if request.method == "POST" else None
    applying = data is not None and data.get("action") == "publish"
    form = MediaForm(data, request.FILES if data is not None else None, applying=applying,
                     revisions=revisions, target=target, initial={
                         "base": base,
                         "operation": "adjust" if background and has_background else "image",
                         "transparency": page.hero_background_transparency,
                     })
    status = 200
    preview = None
    if data is not None:
        if data.get("action") not in {"preview", "publish"}:
            form.is_valid()
            form.add_error(None, "Avval faylni namunada ko‘ring.")
            status = 400
        elif not form.is_valid():
            status = 400
        elif not constant_time_compare(form.cleaned_data["base"], base):
            form.add_error(None, "Bosh sahifa fayli o‘zgargan. Sahifani yangilang.")
            status = 409
        elif applying:
            try:
                changed = save_media(request, form.cleaned_data, target)
            except ValidationError as error:
                form.add_error(None, error)
                status = 409
            else:
                messages.success(request, "Bosh sahifa mediasi yangilandi." if changed else "Saqlanadigan o‘zgarish yo‘q.")
                return redirect(reverse("backoffice_landing_media", query={"target": target} if background else None))
        else:
            proposal = form.cleaned_data["proposal"]
            preview = {"key": digest(request.user, before, proposal), "operation": proposal["operation"]}
            if form.cleaned_data["upload"]:
                preview["name"] = form.cleaned_data["upload"].name
            if background:
                preview["transparency"] = proposal.get(TRANSPARENCY, page.hero_background_transparency)
            if proposal["operation"] in {"restore", "adjust"}:
                candidate = LandingPage(**proposal["files"]) if proposal["operation"] == "restore" else page
                video = getattr(candidate, video_field)
                chosen = video or getattr(candidate, image_field)
                if chosen and not chosen.storage.exists(chosen.name):
                    form.add_error(None, "Oldingi fayl saqlovchida topilmadi.")
                    status, preview = 409, None
                else:
                    preview["url"] = chosen.url if chosen else ""
                    preview["is_video"] = bool(video)
                    if background and proposal["operation"] == "restore":
                        preview["transparency"] = candidate.hero_background_transparency
    if data is not None and not applying and request.headers.get("Accept") == "application/json":
        if preview is None:
            return JsonResponse({"errors": [str(error) for errors in form.errors.values() for error in errors]},
                                status=status)
        return JsonResponse(preview)
    return render(request, "backoffice/landing_media.html", {
        "active_nav": "backoffice", "bo_active": "landing", "counts": {}, "form": form,
        "page": page, "preview": preview, "max_video_mb": MAX_VIDEO_MB, "background": background,
    }, status=status)
