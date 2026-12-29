"""Boshqaruvdagi "Arizalar": ro'yxat va bitta ariza bir sahifada. Qoida va yozuv — `frontend/lead_service.py`."""
from urllib.parse import urlencode
from uuid import UUID

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.http import HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.cache import patch_cache_control
from django.views.decorators.http import require_http_methods

from core.backoffice_capabilities import LEARNER_PII_VIEW, capability_required, has_capability
from core.backoffice_workspace import _nav
from core.flags import flag_enabled
from frontend import home_blocks, home_page, home_service
from frontend import lead_service as service
from frontend.models import HomeLead

Status = HomeLead.Status
TABS = {
    "open": ("Ochiq", service.OPEN_STATUSES),
    "waiting": ("Navbatda", (Status.WAITING,)),
    "closed": ("Yopilgan", (Status.JOINED, Status.DECLINED, Status.SPAM)),
}
EMPTY = {"open": "Hamma arizaga javob berilgan", "waiting": "Navbatda hech kim yo‘q", "closed": "Yopilgan ariza yo‘q"}
ACTIONS = (  # (holat, tugma yozuvi) — dizayndagi tartib: avval bog'lanish, keyin natija
    (Status.CONTACTED, "Bog‘landim"), (Status.JOINED, "Guruhga yozildi"), (Status.WAITING, "Navbatga qo‘yish"),
    (Status.DECLINED, "Yozilmadi"), (Status.SPAM, "Keraksiz"),
)
PAGE_SIZE = 30


def new_lead_count(user):
    """Ish stolidagi qator uchun; ruxsati yo'q xodimda `None`."""
    return HomeLead.objects.filter(status=Status.NEW).count() if has_capability(user, LEARNER_PII_VIEW) else None


def _tab_of(status):
    return next(key for key, (_, statuses) in TABS.items() if status in statuses)


def _uuid(value):
    try:
        return UUID(value or "")
    except ValueError:
        return None


def _url(tab, lead=None):
    query = {"tab": tab, **({"ariza": lead.public_id} if lead else {})}
    return f"{reverse('backoffice_leads')}?{urlencode(query)}"


def _form_open():
    return flag_enabled(home_page.FLAG) and home_blocks.has_lead_form(home_service.read_published()[1])


def _page(request, *, tab, selected=None, error="", note=None, status=200):
    counts = dict(HomeLead.objects.order_by().values_list("status").annotate(Count("pk")))
    page = Paginator(HomeLead.objects.filter(status__in=TABS[tab][1]), PAGE_SIZE).get_page(request.GET.get("page"))
    lead = selected or next(iter(page), None)
    saved_note = ""
    if lead is not None and note is not None:
        # Rad etilgan saqlashda yozilgan matn yo'qolmaydi, boshqa oynada saqlangani ham ko'rinib turadi.
        saved_note = lead.note if lead.note != note.strip() else ""
        lead.note = note
    return render(request, "backoffice/workspace/leads.html", {
        "tabs": [{"key": key, "label": label, "count": sum(counts.get(item, 0) for item in statuses),
                  "url": _url(key), "active": key == tab} for key, (label, statuses) in TABS.items()],
        "tab": tab, "page_obj": page, "lead": lead, "lead_chosen": selected is not None, "lead_error": error,
        "saved_note": saved_note,
        "lead_actions": [item for item in ACTIONS if lead and item[0] != lead.status],
        "empty_text": EMPTY[tab], "form_open": _form_open(), "note_max": HomeLead.NOTE_MAX,
        "workspace_nav": _nav(request, "students"), "frontend_v1_title": "Arizalar", "page_title": "Arizalar",
    }, status=status)


def _apply(request):
    tab = request.POST.get("tab")
    tab = tab if tab in TABS else "open"
    public_id, revision = _uuid(request.POST.get("lead")), request.POST.get("revision", "")
    if public_id is None or not (revision.isascii() and revision.isdecimal() and len(revision) < 10):
        return HttpResponseBadRequest("So‘rov yaroqsiz. Sahifani qayta oching.")
    key, note = {"public_id": public_id, "revision": int(revision)}, request.POST.get("note", "")
    action = request.POST.get("action", "")
    try:
        if action == "delete":
            if request.POST.get("confirmed") != "on":
                raise service.LeadError("O‘chirishni tasdiqlash belgisini qo‘ying.")
            service.delete(request.user, request=request, **key)
            messages.success(request, "Ariza butunlay o‘chirildi.")
            return redirect(_url(tab))
        lead = service.update(request.user, note=note, status=action, request=request, **key)
    except service.LeadError as error:
        current = HomeLead.objects.filter(public_id=public_id).first()
        return _page(request, tab=_tab_of(current.status) if current else tab, selected=current, error=error.message,
                     note=note if current else None, status=error.status)
    messages.success(request, f"{lead.name}: {lead.get_status_display()}" if action else "Eslatma saqlandi.")
    # Holat shu ro'yxatda qolsa ariza ochiq turadi, boshqasiga o'tsa navbatdagisiga qaytiladi.
    return redirect(_url(tab, lead if _tab_of(lead.status) == tab else None))


@login_required
@capability_required(LEARNER_PII_VIEW)
@require_http_methods(["GET", "HEAD", "POST"])
def leads(request):
    if request.method == "POST":
        response = _apply(request)
    else:
        public_id, tab = request.GET.get("ariza"), request.GET.get("tab")
        if tab is not None and tab not in TABS:
            return HttpResponseBadRequest("Ro‘yxatni qayta tanlang.")
        selected = HomeLead.objects.filter(public_id=_uuid(public_id)).first() if public_id else None
        missing = bool(public_id) and selected is None
        response = _page(request, tab=tab or (_tab_of(selected.status) if selected else "open"), selected=selected,
                         error="Bu ariza topilmadi. U o‘chirilgan bo‘lishi mumkin." if missing else "",
                         status=404 if missing else 200)
    patch_cache_control(response, private=True, no_store=True)
    return response
