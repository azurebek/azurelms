import json
import logging
import uuid

from core import realtime_limits
from .commands import failure, submit
from .writer import Rejected, append_event, send_message
from .baseline import prepare_locked
from .models import MessengerUserStream, MessengerEventTransportRoute
from .recovery import inbox_delta, message_window, room_delta
from .reads import advance, unread_count

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Max, Q, Subquery
from django.http import Http404, JsonResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST
from django.views.generic import TemplateView

from ai.skills.registry import SkillRegistry
from cohorts.models import Enrollment, enrollment_active_access_q
from core.upload_validation import validate_upload
from courses.models import Lesson
from .policy import visible_message, visible_messages
from .protocol import client_id, parse_command, CommandError, decode_object, positive_id, message_text as validate_text
from .access import (
    create_user_ai_room,
    get_or_create_ai_draft_room,
    user_can_access_room,
    user_can_use_lesson_context,
    user_has_active_enrollment,
)
from .models import AIResponseRun, ChatRoom, ChatRoomUserState, Message, AIFeedback
from core.flags import flag_enabled
from .frontend_v1 import AIMessengerV1Mixin, HumanMessengerV1Mixin, human_room_links, select_human_room


logger = logging.getLogger(__name__)


def _room_rank(item):
    return (item.last_message_at or item.created_at, item.created_at, item.id)


def _room_sort_key(item):
    return (
        1 if getattr(item, "is_pinned", False) else 0,
        item.last_message_at or item.created_at,
        item.created_at,
        item.id,
    )


def _attach_room_state(user, rooms):
    states = {state.room_id: state for state in ChatRoomUserState.objects.filter(
        user=user, room_id__in=[room.pk for room in rooms],
    )}
    for room in rooms:
        state = states.get(room.pk)
        room.user_state = state
        room.is_pinned = bool(state and state.is_pinned)
        room.unread_count = unread_count(room, user, state)
    return rooms


@login_required
@require_POST
def send_room_message(request, room_id):
    try:
        wait = realtime_limits.transport_delay(request.user.pk)
        if wait:
            raise Rejected("rate_limited", wait)
        form = request.content_type == "application/x-www-form-urlencoded"
        raw = json.dumps({"message": request.POST.get("message"),
                          "client_message_id": request.POST.get("client_message_id")}) if form else request.body
        command = parse_command(raw)
        if command["action"] != "message":
            raise CommandError()
        result = submit(request.user, room_id, command)
    except CommandError as exc:
        return failure(exc)
    except realtime_limits.Unavailable:
        return failure(Rejected("temporary_transport_failure", 1000))
    if form:
        kind = ChatRoom.objects.get(pk=room_id).room_type
        if kind == "ai":
            return redirect("messenger:ai_room", room_id=room_id)
        url = reverse("messenger:tutor" if kind == "private" else "messenger:group")
        return redirect(f"{url}?room={room_id}")
    return JsonResponse({"status": "success", "message": result}, status=200 if result["replayed"] else 201)


@login_required
@require_POST
def mark_room_read(request, room_id):
    try:
        data = decode_object(request.body)
        if set(data) == {"through_message_id"}:
            result = advance(request.user, room_id, message_id=positive_id(data["through_message_id"]))
        elif set(data) == {"through_sequence"}:
            result = advance(request.user, room_id, sequence=positive_id(data["through_sequence"]))
        else:
            raise CommandError()
    except CommandError as exc:
        return failure(exc)
    return JsonResponse(result)


def _build_messenger_rooms(user):
    rooms = []
    for room in ChatRoom.objects.filter(participants=user).select_related("cohort", "course"):
        if not user_can_access_room(user, room):
            continue
        messages = visible_messages(room, user)
        order = ("-sequence",) if room.history_ready else ("-created_at", "-pk")
        latest = messages.order_by(*order).first()
        room.last_message_at = latest.created_at if latest else None
        room.last_message_text = latest.display_text if latest else ""
        room.message_count = messages.count()
        rooms.append(room)
    rooms = _attach_room_state(user, rooms)

    rooms_by_type = {}
    for room in rooms:
        rooms_by_type.setdefault(room.room_type, []).append(room)

    active_cohort_id = (
        Enrollment.objects.filter(enrollment_active_access_q(), student=user)
        .order_by("-joined_at")
        .values_list("cohort_id", flat=True)
        .first()
    )

    group_room = None
    group_candidates = rooms_by_type.get("group", [])
    if group_candidates:
        if active_cohort_id:
            group_room = next((g for g in group_candidates if g.cohort_id == active_cohort_id), None)
        group_room = group_room or max(group_candidates, key=_room_rank)

    tutor_room = None
    tutor_candidates = rooms_by_type.get("private", [])
    if tutor_candidates:
        tutor_room = max(tutor_candidates, key=_room_rank)

    ai_room = None
    ai_candidates = rooms_by_type.get("ai", [])
    if ai_candidates:
        ai_candidates = sorted(ai_candidates, key=_room_sort_key, reverse=True)
        ai_room = ai_candidates[0]

    return {
        "messenger_rooms": rooms,
        "human_rooms": sorted(group_candidates + tutor_candidates, key=_room_sort_key, reverse=True),
        "group_room": group_room,
        "tutor_room": tutor_room,
        "ai_room": ai_room,
        "ai_rooms": ai_candidates,
        "has_active_enrollment": user_has_active_enrollment(user),
    }


def _skill_label(slug):
    if not slug:
        return ""
    try:
        return SkillRegistry().get(slug).name
    except KeyError:
        return slug.replace("_", " ").title()


def _run_used_tools(run):
    tools = (run.metadata or {}).get("used_tools", []) if run else []
    return tools if isinstance(tools, list) else []


def _run_rag_sources(run):
    sources = (run.metadata or {}).get("rag_sources", []) if run else []
    return sources if isinstance(sources, list) else []


def _rag_source_title(sources):
    if not sources:
        return ""
    lines = []
    for source in sources[:4]:
        number = source.get("number", "?")
        label = source.get("label") or " > ".join(
            part
            for part in [
                source.get("course_title", ""),
                source.get("module_title", ""),
                source.get("lesson_title", ""),
            ]
            if part
        )
        lines.append(f"Manba {number}: {label or 'RAG chunk'}")
    return "\n".join(lines)


def _can_manage_message(user, message):
    return (
        user
        and user.is_authenticated
        and message.sender_id == user.id
        and not message.is_ai_response
        and not message.is_deleted
    )


def _attachment_payload(message):
    if not message.attachment_url:
        return None
    return {
        "url": message.attachment_url,
        "name": message.attachment_name or message.attachment.name.rsplit("/", 1)[-1],
        "content_type": message.attachment_content_type,
        "size": message.attachment_size,
        "size_label": message.attachment_size_label,
        "is_image": message.is_image_attachment,
    }


def _message_payload(message, user, *, run=None, last_user_message_id=None):
    sender = message.sender
    is_ai = message.is_ai_response
    payload = {
        "id": message.id,
        "message_id": message.id,
        "sequence": message.sequence,
        "version": message.version,
        "public_id": str(message.public_id) if message.public_id else None,
        "client_message_id": message.client_message_id if message.sender_id == getattr(user, "pk", None) else None,
        "room_id": message.room_id,
        "text": message.display_text,
        "message": message.display_text,
        "sender_id": sender.id if sender else None,
        "sender_name": sender.get_full_name() or sender.username if sender else "Azure AI",
        "is_ai": is_ai,
        "created_at": message.created_at.strftime("%H:%M"),
        "edited_at": message.edited_at.strftime("%H:%M") if message.edited_at else "",
        "is_deleted": message.is_deleted,
        "can_edit": _can_manage_message(user, message),
        "attachment": _attachment_payload(message),
        "revision": _message_revision(message),
    }
    if is_ai:
        payload.update(
            {
                "regenerate_user_message_id": (
                    (run.user_message_id if run else None) or last_user_message_id
                ),
                "ai_skill_slug": run.skill_slug if run else "",
                "ai_skill_label": _skill_label(run.skill_slug) if run else "",
                "ai_used_tools": _run_used_tools(run),
                "ai_rag_sources": _run_rag_sources(run),
            }
        )
    return payload


def _message_revision(message):
    return salted_hmac("messenger-message", json.dumps([
        message.pk, message.text, message.is_deleted, str(message.edited_at),
    ])).hexdigest()


def _stale_message(data, message):
    # Optional precondition keeps legacy clients compatible.
    return "revision" in data and not constant_time_compare(str(data["revision"]), _message_revision(message))


def _broadcast_message_event(message, *, event_type="message_update", user=None):
    channel_layer = get_channel_layer()
    if not channel_layer or MessengerEventTransportRoute.objects.filter(pk=1, mode="v2").exists():
        return
    payload = {"message_id": message.pk}
    payload["room_id"] = message.room_id
    async_to_sync(channel_layer.group_send)(
        f"chat_{message.room_id}",
        {
            "type": "message_update",
            "event_type": event_type,
            "payload": payload,
        },
    )


def recent_history(room, user):
    if not room:
        return []
    order = ("-sequence",) if room.history_ready else ("-created_at", "-pk")
    return list(visible_messages(room, user).select_related("sender").order_by(*order)[:100])[::-1]


def _room_messages(room, user=None):
    messages = recent_history(room, user)
    ai_message_ids = [message.id for message in messages if message.is_ai_response]

    feedback_map = {}
    if user and user.is_authenticated:
        feedback_map = {
            feedback.message_id: feedback
            for feedback in AIFeedback.objects.filter(message_id__in=ai_message_ids, student=user)
        }
    feedback_totals = {
        row["message_id"]: {
            "positive": row["positive_count"],
            "negative": row["negative_count"],
        }
        for row in AIFeedback.objects.filter(message_id__in=ai_message_ids)
        .values("message_id")
        .annotate(
            positive_count=Count("id", filter=Q(rating=AIFeedback.RATING_POSITIVE)),
            negative_count=Count("id", filter=Q(rating=AIFeedback.RATING_NEGATIVE)),
        )
    }
    run_map = {}
    for run in (
        AIResponseRun.objects.filter(ai_message_id__in=ai_message_ids)
        .order_by("-created_at")
        .only("ai_message_id", "user_message_id", "skill_slug", "metadata")
    ):
        run_map.setdefault(run.ai_message_id, run)
    last_user_message_id = None
    for message in messages:
        if not message.is_ai_response and message.sender_id:
            last_user_message_id = message.id
        feedback = feedback_map.get(message.id)
        totals = feedback_totals.get(message.id, {"positive": 0, "negative": 0})
        run = run_map.get(message.id)
        message.display_body = message.display_text
        message.can_manage = _can_manage_message(user, message)
        message.attachment_payload = _attachment_payload(message)
        message.user_feedback_rating = feedback.rating if feedback else None
        message.feedback_positive_count = totals["positive"]
        message.feedback_negative_count = totals["negative"]
        message.ai_regenerate_user_message_id = (run.user_message_id if run else None) or (
            last_user_message_id if message.is_ai_response else None
        )
        message.ai_skill_slug = run.skill_slug if run else ""
        message.ai_skill_label = _skill_label(message.ai_skill_slug)
        message.ai_used_tools = _run_used_tools(run)
        message.ai_rag_sources = _run_rag_sources(run)
        message.ai_rag_source_title = _rag_source_title(message.ai_rag_sources)
    return messages


class _MessengerRoomView(LoginRequiredMixin, TemplateView):
    """Real room context shared by legacy and V1 renderers."""

    active_room = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(_build_messenger_rooms(self.request.user))
        context["active_room"] = self.active_room
        if self.active_room == "ai":
            room_id = self.kwargs.get("room_id")
            if room_id is not None:
                active_chat_room = next((room for room in context["ai_rooms"] if room.id == room_id), None)
                if active_chat_room is None:
                    raise Http404("AI chat topilmadi")
            else:
                active_chat_room = context["ai_room"]
            if self.frontend_v1_enabled:
                context["human_v1_enabled"] = flag_enabled("frontend_v1_messenger")
                if self.platform_calm_enabled and context["human_v1_enabled"]:
                    context["human_rooms"] = human_room_links(context, sort_key=_room_sort_key)
        else:
            active_room_map = {
                "group": context["group_room"],
                "tutor": context["tutor_room"],
            }
            active_chat_room = active_room_map.get(self.active_room)
            if getattr(self, "frontend_v1_enabled", False) or "room" in self.request.GET:
                active_chat_room = select_human_room(self.request, context, self.active_room, active_chat_room, sort_key=_room_sort_key)
                # A flag rollback must not retarget an existing V1 room link.
                context["group_room" if self.active_room == "group" else "tutor_room"] = active_chat_room
        context["active_chat_room"] = active_chat_room
        context["send_nonce"] = uuid.uuid4()
        context["active_ai_room_id"] = active_chat_room.id if self.active_room == "ai" and active_chat_room else None
        if getattr(self, "frontend_v1_enabled", False):
            # The server renders a recent history even with JavaScript disabled.
            context["chat_messages"] = recent_history(active_chat_room, self.request.user)
        else:
            context["chat_messages"] = _room_messages(active_chat_room, self.request.user)
        context["chat_locked"] = self.active_room in {"group", "tutor"} and active_chat_room is None
        if self.active_room == "ai":
            user = self.request.user
            model_choices = user.effective_ai_model_choices()
            context["ai_skills"] = SkillRegistry().all()
            context["ai_model_choices"] = model_choices
            # Kompozitordagi chip joriy tanlovni o'z ustida ko'rsatadi, ya'ni
            # menyuni ochmasdan turib qaysi model/skill ishlayotgani ko'rinadi.
            context["ai_model_current_label"] = dict(model_choices).get(user.ai_model, user.ai_model)
            context["ai_skill_current_label"] = dict(user.effective_ai_skill_choices()).get(
                user.ai_skill, user.ai_skill
            )
            context["active_context_lesson"] = self._active_context_lesson()
        return context

    def _active_context_lesson(self):
        lesson_id = self.request.GET.get("lesson")
        try:
            lesson_id = int(lesson_id)
        except (TypeError, ValueError):
            return None
        lesson = Lesson.objects.select_related("module__course").filter(id=lesson_id).first()
        if lesson and user_can_use_lesson_context(self.request.user, lesson):
            return lesson
        return None


class MessengerAIView(AIMessengerV1Mixin, _MessengerRoomView):
    template_name = "messenger/ai.html"
    active_room = "ai"


class MessengerGroupView(HumanMessengerV1Mixin, _MessengerRoomView):
    template_name = "messenger/group.html"
    active_room = "group"


class MessengerTutorView(HumanMessengerV1Mixin, _MessengerRoomView):
    template_name = "messenger/tutor.html"
    active_room = "tutor"


@login_required
@require_POST
def create_ai_chat(request):
    # Bo'sh xona bo'lsa qayta ishlatiladi — har bosishda yangi bo'sh chat
    # yaralib qolmaydi (ilk xabar yuborilguncha bitta bo'sh xona yetadi).
    room = get_or_create_ai_draft_room(request.user)
    # Only an authorized, bounded numeric lesson can survive the POST redirect.
    raw_lesson = request.POST.get("lesson", "")
    if raw_lesson.isascii() and raw_lesson.isdigit() and len(raw_lesson) <= 18:
        lesson = Lesson.objects.filter(pk=int(raw_lesson)).select_related("module__course").first()
        if lesson and user_can_use_lesson_context(request.user, lesson):
            return redirect(reverse("messenger:ai_room", args=[room.pk]) + f"?lesson={lesson.pk}")
    return redirect("messenger:ai_room", room_id=room.id)


@login_required
@require_POST
def widget_ai_message(request):
    """Floating AzureAI widget xabarini qabul qiladi.

    Lazy room creation: AI xonasi FAQAT haqiqiy xabar yuborilganda yaratiladi.
    Widget ochilib, hech narsa yozilmasa hech qanday xona/yozuv saqlanmaydi.
    Birinchi xabar `room_id` siz keladi → yangi xona yaratiladi va qaytariladi;
    keyingi xabarlar o'sha `room_id` bilan kelib bitta suhbatda davom etadi.
    """
    try:
        data = decode_object(request.body)
        message_text = validate_text(data.get("message"))
    except CommandError as exc:
        return JsonResponse({"status": "error", "code": exc.code, "message": "Xabarni tekshiring."}, status=400)

    try:
        nonce = client_id(data.get("client_message_id", str(uuid.uuid4())))
    except CommandError as exc:
        return failure(exc)
    room = None
    raw_room_id = data.get("room_id")
    if raw_room_id is not None:
        try:
            room = ChatRoom.objects.filter(
                id=int(raw_room_id),
                room_type="ai",
                participants=request.user,
            ).first()
        except (TypeError, ValueError):
            room = None

    if raw_room_id is not None and (not room or not user_can_access_room(request.user, room)):
        return JsonResponse({"status": "error", "code": "access_revoked"}, status=404)
    from django.contrib.auth import get_user_model
    from .tasks import generate_ai_response

    created_room = False
    try:
        with transaction.atomic():
            if room is None:
                get_user_model().objects.select_for_update().get(pk=request.user.pk)
                prior = Message.objects.filter(sender=request.user, client_message_id=nonce,
                                               room__room_type="ai").select_related("room").first()
                if prior:
                    room = prior.room
                else:
                    room = create_user_ai_room(request.user)
                    created_room = True
            saved = send_message(user_id=request.user.pk, room_id=room.pk, nonce=nonce, text=message_text)
    except CommandError as exc:
        return failure(exc)
    user_message = saved.message
    room.refresh_from_db(fields=["name"])
    if saved.replay:
        ai_message_id = AIResponseRun.objects.filter(user_message=user_message).order_by("-pk").values_list(
            "ai_message_id", flat=True,
        ).first()
    else:
        ai_message_id = generate_ai_response.run(
            room_id=room.id, student_id=request.user.id,
            user_question=message_text, user_message_id=user_message.id,
        )
    if not user_can_access_room(request.user, room):
        return failure(Rejected("access_revoked"))
    ai_message = visible_messages(room, request.user).filter(
        pk=ai_message_id, is_deleted=False, is_ai_response=True,
    ).first() if ai_message_id else None

    return JsonResponse(
        {
            "status": "success",
            "room_id": room.id,
            "room_name": room.name,
            "created_room": created_room,
            "room_url": f"/messenger/ai/{room.id}/",
            "user_message": {
                "id": user_message.id,
                "text": user_message.text,
                "created_at": user_message.created_at.strftime("%H:%M"),
            },
            "ai_message": {
                "id": ai_message.id if ai_message else None,
                "text": (
                    ai_message.text
                    if ai_message
                    else "Kechirasiz, hozir javob bera olmadim. Birozdan so'ng qayta urinib ko'ring."
                ),
                "created_at": (ai_message.created_at if ai_message else timezone.now()).strftime("%H:%M"),
            },
        }
    )


@login_required
@never_cache
@transaction.atomic
def get_user_rooms(request):
    """
    Foydalanuvchining barcha chat xonalarini qaytaradi (Guruh, Tutor, AzureAI).
    """
    stream = MessengerUserStream.objects.select_for_update().filter(recipient=request.user).first()
    if "after_user_event_cursor" in request.GET:
        try:
            result = inbox_delta(request.user, request.GET, stream)
        except CommandError as exc:
            return failure(exc)
        return JsonResponse(result, status=409 if "code" in result else 200)
    room_context = _build_messenger_rooms(request.user)
    selected_rooms = room_context["human_rooms"] + room_context["ai_rooms"]

    data = []
    for r in selected_rooms:
        data.append(
            {
                "id": r.id,
                "name": r.name,
                "type": r.room_type,
                "cohort_id": r.cohort.id if r.cohort else None,
                "message_count": r.message_count,
                "last_message_at": r.last_message_at.isoformat() if r.last_message_at else None,
                "last_message_text": r.last_message_text or "",
                "unread_count": getattr(r, "unread_count", 0),
                "is_pinned": getattr(r, "is_pinned", False),
            }
        )

    return JsonResponse({"status": "success", "rooms": data,
                         "snapshot_user_event_cursor": stream.next_user_event_cursor - 1 if stream else 0})


@login_required
@never_cache
@transaction.atomic
def get_room_messages(request, room_id):
    """
    Ma'lum bir chat xonasining eski xabarlarini qaytaradi.
    Faqatgina o'qish huquqi bor xonalar ruxsat etiladi.
    """
    try:
        room = ChatRoom.objects.select_for_update().get(id=room_id)
        if not user_can_access_room(request.user, room):
            return JsonResponse({'status': 'error', 'message': 'Chat xonasi topilmadi yoki huquq yo\'q'}, status=403)
        modes = {"message", "before", "before_sequence", "after_sequence", "around",
                 "after_event_cursor", "client_message_id"} & request.GET.keys()
        if len(modes) > 1:
            raise CommandError()
        if "after_event_cursor" in modes:
            result = room_delta(room, request.user, request.GET)
            return JsonResponse(result, status=409 if "code" in result else 200)
        if modes & {"before_sequence", "after_sequence", "around"}:
            return JsonResponse(message_window(room, request.user, request.GET, next(iter(modes))))
        if "client_message_id" in modes:
            nonce = client_id(request.GET["client_message_id"])
            row = visible_messages(room, request.user).filter(sender=request.user, client_message_id=nonce).first()
            return JsonResponse({"status": "success", "messages": [_message_payload(row, request.user)] if row else []})
        if 'message' in request.GET:
            values = request.GET.getlist('message')
            if len(values) != 1 or not values[0].isascii() or not values[0].isdigit() or len(values[0]) > 18:
                return JsonResponse({'status': 'error', 'message': 'Noto‘g‘ri xabar manzili'}, status=400)
            message = visible_messages(room, request.user).select_related('sender').filter(pk=int(values[0])).first()
            if message is None:
                return JsonResponse({'status': 'error', 'message': 'Xabar topilmadi'}, status=404)
            return JsonResponse({'status': 'success', 'messages': [_message_payload(message, request.user)], 'has_more': False})
        # Oxirgi 100 ta xabarni olib, keyin UI uchun kronologik tartibda qaytaramiz.
        history = visible_messages(room, request.user).select_related('sender')
        if 'before' in request.GET:
            values = request.GET.getlist('before')
            if len(values) != 1 or not values[0].isascii() or not values[0].isdigit() or len(values[0]) > 18:
                return JsonResponse({'status': 'error', 'message': 'Noto‘g‘ri tarix manzili'}, status=400)
            anchor = history.filter(pk=int(values[0])).first()
            if anchor is None:
                return JsonResponse({'status': 'error', 'message': 'Xabar topilmadi'}, status=404)
            if room.history_ready:
                history = history.filter(sequence__lt=anchor.sequence)
            else:
                history = history.filter(Q(created_at__lt=anchor.created_at) | Q(created_at=anchor.created_at, pk__lt=anchor.pk))
        order = ("-sequence",) if room.history_ready else ("-created_at", "-pk")
        recent_messages = list(history.order_by(*order)[:101])
        has_more = len(recent_messages) > 100
        recent_messages = recent_messages[:100]
        recent_messages.reverse()

        ai_message_ids = [message.id for message in recent_messages if message.is_ai_response]
        feedback_map = {
            feedback.message_id: feedback
            for feedback in AIFeedback.objects.filter(
                message_id__in=ai_message_ids,
                student=request.user,
            )
        }
        feedback_totals = {
            row["message_id"]: {
                "positive": row["positive_count"],
                "negative": row["negative_count"],
            }
            for row in AIFeedback.objects.filter(message_id__in=ai_message_ids)
            .values("message_id")
            .annotate(
                positive_count=Count("id", filter=Q(rating=AIFeedback.RATING_POSITIVE)),
                negative_count=Count("id", filter=Q(rating=AIFeedback.RATING_NEGATIVE)),
            )
        }
        run_map = {}
        for run in (
        AIResponseRun.objects.filter(ai_message_id__in=ai_message_ids)
            .order_by("-created_at")
            .only("ai_message_id", "user_message_id", "skill_slug", "metadata")
        ):
            run_map.setdefault(run.ai_message_id, run)

        msgs_data = []
        last_user_message_id = None
        for m in recent_messages:
            if not m.is_ai_response and m.sender_id:
                last_user_message_id = m.id
            user_feedback = feedback_map.get(m.id)
            totals = feedback_totals.get(m.id, {"positive": 0, "negative": 0})
            run = run_map.get(m.id)
            payload = _message_payload(m, request.user, run=run, last_user_message_id=last_user_message_id)
            payload.update({
                'feedback': (
                    {
                        'rating': user_feedback.rating,
                        'comment': user_feedback.comment,
                    }
                    if user_feedback
                    else None
                ),
                'feedback_totals': totals if m.is_ai_response else None,
            })
            msgs_data.append(payload)

        # Additive read-only projection for reconnect; no provider request here.
        # Only this user's runs in this room/page, never raw provider diagnostics.
        ai_runs = {}
        if room.room_type == "ai":
            latest_runs = AIResponseRun.objects.filter(
                room=room, student=request.user,
                user_message_id__in=[m.pk for m in recent_messages if m.sender_id == request.user.pk],
            ).order_by().values("user_message_id").annotate(latest=Max("pk")).values("latest")
            for run in AIResponseRun.objects.filter(pk__in=Subquery(latest_runs)).order_by("pk").values("pk", "user_message_id", "status", "ai_message_id"):
                ai_runs.setdefault(run["user_message_id"], {
                    "run_id": run["pk"], "user_message_id": run["user_message_id"],
                    "status": run["status"], "ai_message_id": run["ai_message_id"],
                })
        return JsonResponse({'status': 'success', 'messages': msgs_data, 'has_more': has_more,
                             'before': recent_messages[0].pk if has_more else None,
                             'snapshot_event_cursor': room.next_event_cursor - 1,
                             'snapshot_message_sequence': room.next_sequence - 1,
                             'ai_runs': list(ai_runs.values())})

    except CommandError as exc:
        return failure(exc)
    except ChatRoom.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Chat xonasi topilmadi yoki huquq yo\'q'}, status=403)


@login_required
def chat_assistant_profile(request):
    """AzureAI kartasi — u odam emas, shuning uchun alohida yo'l."""
    from .profile_service import assistant_card

    return JsonResponse({"status": "ok", "profile": assistant_card(request.user)})


@login_required
def chat_profile(request, user_id):
    """Suhbatdoshning profil kartasi (o'ngdagi panel uchun).

    Ruxsat `profile_service` da: umumiy xonasi bo'lmagan odam hech narsa
    ko'rmaydi, aloqa ma'lumotlari esa faqat xodimga va odamning o'ziga.
    """
    from .profile_service import profile_card

    card = profile_card(request.user, user_id)
    if card is None:
        return JsonResponse({"status": "error", "message": "Topilmadi."}, status=404)
    return JsonResponse({"status": "ok", "profile": card})


@login_required
@require_POST
@transaction.atomic
def toggle_room_pin(request, room_id):
    room = ChatRoom.objects.select_for_update().filter(id=room_id).first()
    if not room or not user_can_access_room(request.user, room):
        return JsonResponse({"status": "error", "message": "Chat xonasi topilmadi"}, status=404)

    state, _ = ChatRoomUserState.objects.get_or_create(user=request.user, room=room)
    state.is_pinned = not state.is_pinned
    room.memberships.filter(user=request.user, state="active").update(is_pinned=state.is_pinned)
    state.save(update_fields=["is_pinned", "updated_at"])
    return JsonResponse({"status": "success", "room_id": room.id, "is_pinned": state.is_pinned})


def _mutation_response(view):
    from functools import wraps
    from .history import HistoryConflict

    @wraps(view)
    def guarded(*args, **kwargs):
        try:
            return view(*args, **kwargs)
        except Rejected as exc:
            return failure(exc)
        except HistoryConflict:
            return failure(Rejected("temporary_transport_failure", 1000))
    return guarded


def _locked_message(message_id, user):
    room_id = Message.objects.filter(pk=message_id).values_list("room_id", flat=True).first()
    room = ChatRoom.objects.select_for_update().filter(pk=room_id).first()
    if not room or not user_can_access_room(user, room):
        return None
    prepare_locked(room)
    message = visible_messages(room, user).select_for_update(of=("self",)).filter(pk=message_id).first()
    if message:
        message.room = room
    return message


@login_required
@require_POST
@_mutation_response
@transaction.atomic
def edit_message(request, message_id):
    message = _locked_message(message_id, request.user)
    if not message:
        return JsonResponse({"status": "error", "message": "Xabar topilmadi"}, status=404)
    if not _can_manage_message(request.user, message):
        return JsonResponse({"status": "error", "message": "Bu xabarni tahrirlab bo'lmaydi"}, status=403)

    try:
        data = decode_object(request.body)
        text = validate_text(data.get("text"))
    except CommandError as exc:
        return JsonResponse({"status": "error", "code": exc.code, "message": "Xabarni tekshiring."}, status=400)
    if _stale_message(data, message):
        return JsonResponse({"status": "error", "message": "Xabar o‘zgargan. Tarixni yangilab qayta oching."}, status=409)
    message.text = text
    message.edited_at = timezone.now()
    message.version += 1
    message.save(update_fields=["text", "edited_at", "version"])
    append_event(message.room, message, "message.edited")
    transaction.on_commit(lambda: _broadcast_message_event(message, event_type="message_edited", user=request.user), robust=True)
    return JsonResponse({"status": "success", "message": _message_payload(message, request.user)})


@login_required
@require_POST
@_mutation_response
@transaction.atomic
def delete_message(request, message_id):
    message = _locked_message(message_id, request.user)
    if not message:
        return JsonResponse({"status": "error", "message": "Xabar topilmadi"}, status=404)
    if not _can_manage_message(request.user, message):
        return JsonResponse({"status": "error", "message": "Bu xabarni o'chirib bo'lmaydi"}, status=403)

    try:
        data = decode_object(request.body or "{}") if request.content_type == "application/json" else {}
    except CommandError:
        data = None
    if not isinstance(data, dict):
        return JsonResponse({"status": "error", "message": "Noto‘g‘ri xabar"}, status=400)
    if _stale_message(data, message):
        return JsonResponse({"status": "error", "message": "Xabar o‘zgargan. Tarixni yangilab qayta oching."}, status=409)

    message.is_deleted = True
    message.deleted_at = timezone.now()
    message.edited_at = None
    message.text = ""
    message.version += 1
    message.save(update_fields=["is_deleted", "deleted_at", "edited_at", "text", "version"])
    append_event(message.room, message, "message.deleted")
    transaction.on_commit(lambda: _broadcast_message_event(message, event_type="message_deleted", user=request.user), robust=True)
    return JsonResponse({"status": "success", "message": _message_payload(message, request.user)})


@login_required
@require_POST
def upload_message_attachment(request):
    try:
        room_id = positive_id(request.POST.get("room_id"))
    except CommandError as exc:
        return failure(exc)
    room = ChatRoom.objects.filter(id=room_id).first()
    if not room or not user_can_access_room(request.user, room):
        return JsonResponse({"status": "error", "message": "Chat xonasi topilmadi"}, status=404)

    upload = request.FILES.get("file")
    if not upload:
        return JsonResponse({"status": "error", "message": "Fayl tanlanmagan"}, status=400)
    # Hajm va tur tekshiruvi baytlar bo'yicha: `attachment_content_type` brauzer
    # yuboradigan qiymat va unga ishonib bo'lmaydi (A0b).
    try:
        validate_upload(upload, profile="document")
    except ValidationError as exc:
        return JsonResponse({"status": "error", "message": exc.messages[0]}, status=400)

    text = str(request.POST.get("text", "") or "").strip()
    try:
        saved = send_message(
            user_id=request.user.pk, room_id=room.pk,
            nonce=request.POST.get("client_message_id", str(uuid.uuid4())), text=text, upload=upload,
        )
    except CommandError as exc:
        return failure(exc)
    message = saved.message
    if saved.replay:
        return JsonResponse({"status": "success", "replayed": True, "message": _message_payload(message, request.user)})
    transaction.on_commit(lambda: _broadcast_message_event(
        message, event_type="message_uploaded", user=request.user,
    ), robust=True)

    # AI xonasiga PDF/rasm yuklansa (yoki izohli fayl kelsa) — AI o'zi javob boshlaydi.
    upload_name = (upload.name or "").lower()
    upload_type = (getattr(upload, "content_type", "") or "").lower()
    is_pdf = upload_name.endswith(".pdf") or "pdf" in upload_type
    is_image = upload_type.startswith("image/") or upload_name.endswith(
        (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp")
    )
    if room.room_type == "ai" and (is_pdf or is_image or text):
        from .tasks import generate_ai_response

        if text:
            question = text
        elif is_pdf:
            question = "Men PDF hujjat yukladim — qisqacha mazmunini aytib bera olasanmi?"
        else:
            question = "Men rasm yubordim — unda nima ko'rinayotganini aytib bera olasanmi?"
        try:
            generate_ai_response.delay(
                room_id=room.id,
                student_id=request.user.id,
                user_question=question,
                user_message_id=message.id,
            )
        except Exception:
            logger.warning("messenger.attachment_dispatch_failed")

    return JsonResponse({"status": "success", "message": _message_payload(message, request.user)})


@login_required
@require_POST
def submit_ai_feedback(request, message_id):
    try:
        msg = Message.objects.select_related("room").get(id=message_id, is_ai_response=True)
        if not visible_message(msg, request.user):
            return JsonResponse({'status': 'error', 'message': 'Forbidden'}, status=403)

        data = decode_object(request.body)
        rating = data.get('rating')
        comment = str(data.get('comment', '') or '').strip()

        if rating not in [AIFeedback.RATING_POSITIVE, AIFeedback.RATING_NEGATIVE]:
            return JsonResponse({'status': 'error', 'message': 'Invalid rating'}, status=400)

        feedback, _ = AIFeedback.objects.update_or_create(
            message=msg,
            student=request.user,
            defaults={
                'rating': rating,
                'comment': comment
            }
        )
        totals = AIFeedback.objects.filter(message=msg).aggregate(
            positive_count=Count("id", filter=Q(rating=AIFeedback.RATING_POSITIVE)),
            negative_count=Count("id", filter=Q(rating=AIFeedback.RATING_NEGATIVE)),
        )
        return JsonResponse(
            {
                'status': 'success',
                'feedback': {
                    'rating': feedback.rating,
                    'comment': feedback.comment,
                },
                'feedback_totals': {
                    'positive': totals["positive_count"],
                    'negative': totals["negative_count"],
                },
            }
        )
    except Message.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Message not found'}, status=404)
    except CommandError:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)
    except Exception:
        logger.error("messenger.feedback_failed")
        return JsonResponse({'status': 'error', 'message': 'Amal bajarilmadi.'}, status=500)
