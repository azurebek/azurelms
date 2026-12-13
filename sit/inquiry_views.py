import uuid

from django import forms
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from core.access import is_control_center_owner

from .inquiry_service import OPEN_STATUSES, OWNER_TRANSITIONS, submit_inquiry, transition_inquiry
from .models import SITInquiry, SITInquiryReply, UniversityProgram
from .public import effective_universities


class InquiryForm(forms.Form):
    goal = forms.CharField(
        label="Savolingiz yoki o‘qish maqsadingiz", max_length=800,
        widget=forms.Textarea(attrs={"rows": 4}),
        help_text="Pasport, hujjat raqami va sog‘liqqa oid ma’lumotlarni yozmang.",
    )
    program = forms.ModelChoiceField(queryset=UniversityProgram.objects.none(), required=False, label="Dastur")
    channel = forms.ChoiceField(label="Bog‘lanish usuli", choices=SITInquiry.Channel.choices)
    notice = forms.BooleanField(label="Savolimni SIT yordam jamoasi ko‘rib chiqishini tushundim.")
    key = forms.UUIDField(widget=forms.HiddenInput)

    def __init__(self, *args, university, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["program"].queryset = UniversityProgram.objects.filter(
            faculty__university=university, is_active=True, faculty__is_active=True,
        ).select_related("faculty").order_by("name", "id")
        if not user.telegram_id:
            self.fields["channel"].choices = [(SITInquiry.Channel.ACCOUNT, SITInquiry.Channel.ACCOUNT.label)]


class RevisionForm(forms.Form):
    revision = forms.IntegerField(min_value=0, max_value=2147483647, widget=forms.HiddenInput)


class StatusForm(RevisionForm):
    status = forms.ChoiceField(label="Yangi holat", choices=SITInquiry.Status.choices)
    reason = forms.ChoiceField(label="Sabab", choices=[
        ("progress", "Murojaat bo‘yicha ish davom etdi"),
        ("closed_by_owner", "Murojaat yopildi"),
        ("spam", "Spam"),
        ("reopen_requested", "Qayta ko‘rib chiqish so‘raldi"),
    ])
    reply = forms.CharField(
        label="Murojaatchiga javob", required=False, max_length=800,
        widget=forms.Textarea(attrs={"rows": 4}),
        help_text="Javob murojaatchining hisobida ko‘rinadi.",
    )

    def __init__(self, *args, inquiry, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["status"].widget.choices = [
            (status, status.label) for status in OWNER_TRANSITIONS.get(inquiry.status, ())
        ]


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def inquiry_create(request, slug):
    university = get_object_or_404(effective_universities(), slug=slug, application_help_enabled=True)
    form = InquiryForm(
        request.POST if request.method == "POST" else None, university=university, user=request.user,
        initial={"key": uuid.uuid4(), "channel": SITInquiry.Channel.ACCOUNT},
    )
    status = 200
    if request.method == "POST":
        status = 400
        if form.is_valid():
            data = form.cleaned_data
            try:
                inquiry = submit_inquiry(
                    user=request.user, slug=slug, goal=data["goal"], channel=data["channel"], key=data["key"],
                    notice_acknowledged=data["notice"], program_id=data["program"].pk if data["program"] else None,
                )
            except ValidationError as exc:
                form.add_error(None, exc)
                status = {"request_conflict": 409, "rate_limit": 429}.get(exc.code, 400)
            else:
                return redirect(inquiry)
    return render(request, "sit/inquiry_form.html", {"form": form, "university": university}, status=status)


@never_cache
@login_required
@require_http_methods(["GET"])
def inquiry_list(request):
    page = Paginator(SITInquiry.objects.filter(user=request.user), 25).get_page(request.GET.get("page"))
    return render(request, "sit/inquiry_list.html", {"page": page})


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def inquiry_detail(request, public_id):
    inquiry = get_object_or_404(SITInquiry, public_id=public_id, user=request.user)
    form = RevisionForm(
        request.POST if request.method == "POST" else None, initial={"revision": inquiry.state_revision},
    )
    status = 200
    if request.method == "POST":
        status = 400
        if form.is_valid():
            try:
                transition_inquiry(
                    actor=request.user, public_id=public_id, expected_revision=form.cleaned_data["revision"],
                    status=SITInquiry.Status.CANCELLED, withdraw=True,
                )
            except ValidationError as exc:
                form.add_error(None, exc)
                status = 409 if exc.code == "stale" else 400
            else:
                return redirect(inquiry)
    return render(request, "sit/inquiry_detail.html", {
        "inquiry": inquiry, "can_withdraw": inquiry.status in OPEN_STATUSES, "form": form,
        "replies": SITInquiryReply.objects.filter(event__inquiry=inquiry).select_related("event").order_by(
            "event__state_revision",
        ),
    }, status=status)


@never_cache
@login_required
@user_passes_test(is_control_center_owner, login_url="backoffice_workspace_home")
@require_http_methods(["GET"])
def owner_queue(request):
    inquiries = SITInquiry.objects.order_by("created_at", "pk")
    selected_status = request.GET.get("status", "")
    if selected_status == "":
        inquiries = inquiries.filter(status__in=OPEN_STATUSES)
    elif selected_status in SITInquiry.Status.values:
        inquiries = inquiries.filter(status=selected_status)
    elif selected_status != "all":
        return HttpResponse(status=400)
    page = Paginator(inquiries, 25).get_page(request.GET.get("page"))
    return render(request, "backoffice/sit_inquiry_queue.html", {
        "page": page, "selected_status": selected_status, "status_choices": SITInquiry.Status.choices,
    })


@never_cache
@login_required
@user_passes_test(is_control_center_owner, login_url="backoffice_workspace_home")
@require_http_methods(["GET", "POST"])
def owner_detail(request, public_id):
    inquiry = get_object_or_404(SITInquiry.objects.select_related("user"), public_id=public_id)
    form = StatusForm(
        request.POST if request.method == "POST" else None,
        inquiry=inquiry, initial={"revision": inquiry.state_revision},
    )
    status = 200
    if request.method == "POST":
        status = 400
        if form.is_valid():
            data = form.cleaned_data
            try:
                transition_inquiry(
                    actor=request.user, public_id=public_id, expected_revision=data["revision"],
                    status=data["status"], reason=data["reason"], reply=data["reply"],
                )
            except ValidationError as exc:
                form.add_error(None, exc)
                status = 409 if exc.code == "stale" else 400
            else:
                return redirect("sit_backoffice:inquiry_detail", public_id=public_id)
    return render(request, "backoffice/sit_inquiry_detail.html", {
        "inquiry": inquiry, "events": inquiry.events.select_related("actor", "reply"), "form": form,
        "can_update": inquiry.status in OWNER_TRANSITIONS,
    }, status=status)
