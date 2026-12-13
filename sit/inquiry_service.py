from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import salted_hmac

from core.access import is_control_center_owner
from users.models import Notification

from .models import SITInquiry, SITInquiryEvent, SITInquiryReply, SITInquiryRequest, UniversityProgram
from .public import effective_universities


NOTICE_VERSION = "inquiry-v1"
REQUEST_WINDOW = timedelta(hours=24)
MAX_NEW_PER_WINDOW = 5
Status = SITInquiry.Status
OPEN_STATUSES = (Status.NEW, Status.CONTACTED, Status.QUALIFIED, Status.IN_PROGRESS)
OWNER_TRANSITIONS = {
    Status.NEW: (Status.CONTACTED, Status.CANCELLED, Status.SPAM),
    Status.CONTACTED: (Status.QUALIFIED, Status.CANCELLED, Status.SPAM),
    Status.QUALIFIED: (Status.IN_PROGRESS, Status.COMPLETED, Status.CANCELLED),
    Status.IN_PROGRESS: (Status.COMPLETED, Status.CANCELLED),
    Status.CANCELLED: (Status.CONTACTED,),
}


@transaction.atomic
def submit_inquiry(*, user, slug, goal, channel, key, notice_acknowledged, program_id=None):
    # Serialize the user's requests while allowing notifications from a
    # concurrent transaction to reference this account.
    user = get_user_model().objects.select_for_update(no_key=True).get(pk=user.pk)
    if not user.is_active:
        raise PermissionDenied
    goal = goal.strip()
    if not notice_acknowledged or not 1 <= len(goal) <= 800:
        raise ValidationError("Savolingizni yozing va ma’lumotdan foydalanish tartibini tasdiqlang.")
    if channel not in SITInquiry.Channel.values:
        raise ValidationError("Aloqa usulini tanlang.")
    if channel == SITInquiry.Channel.TELEGRAM and not user.telegram_id:
        raise ValidationError("Avval Telegram hisobingizni ulang yoki AzureLMS bildirishnomasini tanlang.")
    fingerprint = salted_hmac(
        "sit-inquiry-request-v1", repr((slug, program_id, goal, channel)), algorithm="sha256",
    ).hexdigest()
    existing = SITInquiryRequest.objects.filter(user=user, key=key).select_related("inquiry").first()
    if existing:
        if existing.fingerprint != fingerprint:
            raise ValidationError("Bu yuborish raqami ishlatilgan. Yangi formani oching.", code="request_conflict")
        return existing.inquiry

    university = effective_universities().select_for_update().filter(
        slug=slug, application_help_enabled=True,
    ).first()
    if not university:
        raise ValidationError("Bu universitet uchun murojaat qabul qilish yopilgan.")
    program = None
    if program_id is not None:
        program = UniversityProgram.objects.filter(
            pk=program_id, faculty__university=university, faculty__is_active=True, is_active=True,
        ).first()
        if not program:
            raise ValidationError("Tanlangan dastur hozir katalogda ochiq emas.")

    recent = SITInquiry.objects.filter(user=user, created_at__gte=timezone.now() - REQUEST_WINDOW)
    inquiry = recent.filter(university=university, program=program, status__in=OPEN_STATUSES).first()
    if inquiry is None:
        if recent.count() >= MAX_NEW_PER_WINDOW:
            raise ValidationError("24 soat ichida beshtagacha yangi murojaat yuborish mumkin.", code="rate_limit")
        inquiry = SITInquiry.objects.create(
            user=user, university=university, program=program, goal=goal, channel=channel,
            university_snapshot={
                "name": university.name,
                "slug": university.slug,
                "program": program.name if program else "",
            },
            privacy_notice_version=NOTICE_VERSION,
        )
        SITInquiryEvent.objects.create(
            inquiry=inquiry, actor=user, actor_role="requester", status=Status.NEW,
            state_revision=0, reason_code="submitted",
        )
        for owner in get_user_model().objects.filter(is_active=True, is_superuser=True):
            Notification.objects.create(
                recipient=owner,
                external_key=f"sit-inquiry-{inquiry.public_id}-new",
                title="SIT uchun yangi murojaat",
                message="Murojaatni boshqaruv panelida ko‘ring.",
                url=reverse("sit_backoffice:inquiry_detail", args=[inquiry.public_id]),
                category=Notification.CATEGORY_SYSTEM,
            )
    SITInquiryRequest.objects.create(user=user, key=key, inquiry=inquiry, fingerprint=fingerprint)
    return inquiry


@transaction.atomic
def transition_inquiry(*, actor, public_id, expected_revision, status, withdraw=False, reason="", reply=""):
    inquiry = SITInquiry.objects.select_for_update().get(public_id=public_id)
    previous_status = inquiry.status
    if withdraw:
        if not actor.is_active or inquiry.user_id != actor.pk:
            raise PermissionDenied
        allowed = (Status.CANCELLED,) if previous_status in OPEN_STATUSES else ()
        reason = "user_withdrawn"
    else:
        if not is_control_center_owner(actor):
            raise PermissionDenied
        allowed = OWNER_TRANSITIONS.get(previous_status, ())
    if inquiry.state_revision != expected_revision:
        raise ValidationError("Murojaat holati o‘zgargan. Sahifani yangilang.", code="stale")
    if status not in allowed:
        raise ValidationError("Bu holatga o‘tish mumkin emas.")
    if not withdraw:
        expected_reason = "reopen_requested" if previous_status == Status.CANCELLED else {
            Status.CANCELLED: "closed_by_owner", Status.SPAM: "spam",
        }.get(status, "progress")
        if reason != expected_reason:
            raise ValidationError("Bu o‘zgarish uchun mos sababni tanlang.")
        reply = reply.strip()
        if len(reply) > 800:
            raise ValidationError("Javob 800 belgidan oshmasligi kerak.")
        if (inquiry.user_id and status == Status.CONTACTED
                and inquiry.channel == SITInquiry.Channel.ACCOUNT and not reply):
            raise ValidationError("Hisob orqali bog‘lanish uchun murojaatchiga javob yozing.")

    now = timezone.now()
    if status == Status.CONTACTED and not inquiry.first_contacted_at:
        inquiry.first_contacted_at = now
    if status == Status.QUALIFIED and not inquiry.qualified_at:
        inquiry.qualified_at = now
    inquiry.closed_at = now if status not in OPEN_STATUSES else None
    inquiry.status = status
    inquiry.state_revision += 1
    inquiry.save(update_fields=["status", "state_revision", "first_contacted_at", "qualified_at", "closed_at"])
    event = SITInquiryEvent.objects.create(
        inquiry=inquiry, actor=actor, actor_role="requester" if withdraw else "owner",
        previous_status=previous_status, status=status, state_revision=inquiry.state_revision, reason_code=reason,
    )
    if not withdraw and inquiry.user_id:
        if reply:
            SITInquiryReply.objects.create(event=event, body=reply)
        notification = Notification(
            recipient_id=inquiry.user_id,
            external_key=f"sit-inquiry-{inquiry.public_id}-{inquiry.state_revision}",
            title="SIT murojaati holati yangilandi",
            message=inquiry.get_status_display(),
            url=inquiry.get_absolute_url(),
            category=Notification.CATEGORY_SYSTEM,
        )
        if inquiry.channel == SITInquiry.Channel.ACCOUNT:
            # The ordinary post_save handler mirrors notifications to Telegram.
            Notification.objects.bulk_create([notification])
        else:
            notification.save()
    return inquiry
