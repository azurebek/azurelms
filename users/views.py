from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView, TemplateView, ListView, View
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth import update_session_auth_hash, login as auth_login
from django.utils import timezone
from django.db import transaction
from django.db.models import Count, Prefetch, Q
import datetime
import calendar
from urllib.parse import quote
from .forms import CustomUserCreationForm, ProfileFieldsForm
from django.utils.http import url_has_allowed_host_and_scheme
from .models import CustomUser, Notification
from django.shortcuts import redirect, render, get_object_or_404
from cohorts.models import Enrollment, Attendance, Cohort, PaymentReceipt, enrollment_active_access_q
from cohorts.attendance_service import upsert_attendance_and_xp
from courses.models import Certificate as CourseCertificate
from courses.models import Course, LessonProgress
from gamification.models import EarnedBadge
from frontend.models import LegalPage
from django.core.exceptions import ValidationError
from django.core.signing import TimestampSigner
from django.conf import settings
from django.http import HttpResponseBadRequest, JsonResponse
from courses.models import Lesson
import os

from core.upload_validation import validate_upload
from core.frontend_v1 import FrontendV1Mixin
from .frontend_v1_account import AccountV1Mixin
from .frontend_v1_settings import SettingsV1Mixin, SettingsWriteGuard
from .preferences import save_ai_preference
from .frontend_v1_auth import AuthV1Mixin
from .frontend_v1_records import RecordsV1Mixin, notification_target, notification_return
import uuid

def home_view(request):
    """
    Renders the landing page for guests.
    Redirects authenticated users straight to the dashboard.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'index.html')


class RegisterView(AuthV1Mixin, CreateView):
    """Ro'yxatdan o'tish — va odam qayerga bormoqchi bo'lganini unutmaslik.

    Kirishni talab qiladigan sahifaga bosgan mehmon
    `/users/login/?next=/checkout/course/7/` ga tushadi. U yerdan
    «Ro'yxatdan o'tish» ga o'tsa `next` yo'qolardi va odam ro'yxatdan
    o'tib bo'lib dashboardga tushardi — to'lamoqchi bo'lgan kursini
    qaytadan qidirishga majbur.

    `next` shu yerdan onboardinggacha olib boriladi. Tekshiruv
    `_safe_next` da: faqat shu saytning ichki manzili qabul qilinadi,
    aks holda ochiq redirect bo'lardi.
    """

    form_class = CustomUserCreationForm
    template_name = 'registration/register.html'
    frontend_v1_template = 'frontend_v1/auth_register.html'
    frontend_v1_title = 'Hisob yarating'
    auth_intro = 'Ma’lumotlaringizni kiriting. Keyingi tanishuv bosqichini o‘tkazib yuborish mumkin.'
    auth_aside_title = 'Ro‘yxatdan keyin'
    auth_aside_items = (
        'Qisqa tanishuv: maqsadingiz va darajangiz',
        'Kursni tanlab, guruhga yozilasiz',
        'Darslar, mashqlar va ustoz izohlari bitta o‘quv maydonida',
    )
    success_url = reverse_lazy('onboarding_choice')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('dashboard')
        # Tekshiruv `dispatch` da: sahifani yashirish yetmaydi, formani
        # to'g'ridan-to'g'ri POST qilish mumkin. Mavjud foydalanuvchilar
        # kirishda davom etadi — yopilishi kerak bo'lgani ro'yxatdan o'tish.
        from users.registration_policy import CHANNEL_WEB, can_create_account

        if not can_create_account(CHANNEL_WEB, request).allowed:
            if self.frontend_v1_enabled:
                self.object = None
                self.frontend_v1_template = 'frontend_v1/auth_register_closed.html'
                self.frontend_v1_title = 'Ro‘yxatdan o‘tish yopiq'
                self.auth_intro = 'Hozircha yangi hisob ochilmaydi. Mavjud hisob bilan kirish mumkin.'
                self.auth_aside_title = 'Hozir nima qilish mumkin'
                self.auth_aside_items = (
                    'Mavjud hisobingiz bilan kirishingiz mumkin',
                    'Kurslar va tariflarni ochiq ko‘rishingiz mumkin',
                    'Yangi hisoblar ochilganda shu sahifa yana ishlaydi',
                )
                return self.render_to_response(self.get_context_data(form=None))
            # Kirish havolasi kursga qaytish niyatini (`next`) yo'qotmaydi (PUB1.3d).
            return render(request, 'registration/register_closed.html', {"next": _safe_next(request, "")}, status=200)
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        # Bir IP'dan oynada cheklangan son yangi hisob (PUB1.0c) va xato urinish
        # (PUB1.4c): baza/email toshqini va band emailni sinab chiqish to'xtaydi.
        # Ro'yxat yopiq bo'lsa dispatch allaqachon rad etgan.
        from users import auth_abuse

        decision = auth_abuse.registration_blocked(request)
        if not decision.allowed:
            self.object = None
            # Bog'lanmagan forma: bog'langani xatoni chizish uchun to'liq
            # tekshirilardi — band-email tekshiruvi ham — va limitdan keyin ham
            # emailni sinab chiqish mumkin bo'lardi (PUB1.4c).
            self._auth_throttled = True
            form = self.get_form()
            form.cleaned_data = {}
            form.add_error(None, decision.message)
            return auth_abuse.apply_throttle_headers(self.form_invalid(form), decision)
        self.object = None
        form = self.get_form()
        if form.is_valid():
            return self.form_valid(form)
        # Xato bilan qaytgan urinish ham sanaladi: aks holda band-email xatosi
        # orqali begona emaillarni cheksiz sinab chiqish mumkin edi.
        auth_abuse.record_registration_failure(request)
        return self.form_invalid(form)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        if getattr(self, "_auth_throttled", False):
            kwargs.pop("data", None)
            kwargs.pop("files", None)
            # Kiritilgan ism va email saqlanadi (qayta yozish shart emas), parol yo'q.
            kwargs["initial"] = {
                **kwargs.get("initial", {}),
                **{name: self.request.POST.get(name, "")[:254] for name in ("first_name", "last_name", "email")},
            }
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Shablon buni yashirin maydonga va «Kirish» havolasiga qo'yadi.
        context["next"] = _safe_next(self.request, "")
        # Kurs sahifasidan kelgan bo'lsa — qayerga qaytishi aytiladi (PUB1.4b).
        from frontend import public_intent

        context["auth_intent"] = public_intent.describe(context["next"])
        return context

    def get_success_url(self):
        destination = _safe_next(self.request, "")
        if not destination:
            return str(self.success_url)
        return f"{self.success_url}?next={quote(destination, safe='')}"

    def form_valid(self, form):
        self.object = form.save()
        from users import auth_abuse

        auth_abuse.record_registration(self.request)
        # Wizard yakunida darhol login qilamiz — onboardingdan keyin dashboardga.
        auth_login(self.request, self.object, backend='users.backends.EmailOrUsernameBackend')
        messages.success(self.request, "Xush kelibsiz! Hisobingiz tayyor.")
        return redirect(self.get_success_url())

    # Xato xulosasi formaning o'zida (bir marta, maydonlar soni bilan) — flash xabar
    # uni takrorlardi (PUB1.4b).

class OnboardingChoiceView(LoginRequiredMixin, AuthV1Mixin, TemplateView):
    template_name = 'registration/onboarding_choice.html'
    frontend_v1_template = 'frontend_v1/auth_onboarding.html'
    frontend_v1_title = 'Xush kelibsiz!'
    auth_intro = 'Maqsadingiz va til darajangiz haqida aytib berishingiz mumkin. Bu bosqich majburiy emas.'
    auth_aside_title = 'Tanlov sizda'
    auth_aside_items = (
        'Azure AI bilan qisqa tanishuvdan o‘ting',
        'Yoki bu bosqichni hozircha o‘tkazib yuboring',
        'Keyin o‘quv maydonida davom eting',
    )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # `next` bor bo'lsa «Tezkor anketa» dashboardga emas, odam
        # boshidan bormoqchi bo'lgan sahifaga olib boradi. AI suhbati
        # yo'li bu yerda `next` ni ko'tarmaydi: u ataylab tanlangan uzoq
        # yo'l va oxiri messenger'da tugaydi.
        context["next"] = _safe_next(self.request, "")
        from frontend import public_intent

        context["auth_intent"] = public_intent.describe(context["next"])
        # Matn faqat kontekst rostdan yoqilganda ko'rsatiladi: aks holda
        # sahifa «AI hisobga oladi» deb va'da qilib, hech narsa qilmagan
        # bo'lardi. Bayroq yoki xotira o'chirilsa qator ham yo'qoladi.
        from users.onboarding_context import onboarding_context_enabled

        context["onboarding_context_enabled"] = onboarding_context_enabled(self.request.user)
        return context

class StartSmartOnboardingView(LoginRequiredMixin, View):
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        from messenger.models import SmartFormSession
        from messenger.writer import send_service_message
        from django.contrib.auth import get_user_model

        get_user_model().objects.select_for_update().get(pk=request.user.pk)

        # Bitta faol onboarding sessiyasi yetarli — qayta bosilsa o'sha xonaga qaytamiz
        existing = (
            SmartFormSession.objects.filter(
                chat_room__participants=request.user, chat_room__learner=request.user,
                chat_room__kind="ai_private",
                schema_name='user_onboarding',
                status__in=SmartFormSession.ACTIVE_STATUSES,
            )
            .select_related('chat_room')
            .first()
        )
        if existing:
            return redirect('messenger:ai_room', room_id=existing.chat_room_id)

        from messenger.policy import private_topic
        room = private_topic(request.user, 'Azure AI Onboarding')

        SmartFormSession.objects.create(
            chat_room=room,
            schema_name='user_onboarding',
        )
        # Xona bo'sh ochilmasin — AI birinchi savolni beradi
        first_name = request.user.first_name or "do'stim"
        send_service_message(
            room_id=room.pk, scope="onboarding", key=room.pk, ai=True, owner_id=request.user.pk,
            text=(
                f"Salom, {first_name}! 👋 Men Azure AI man. "
                "Sizga mos o'quv rejasini tuzishim uchun bir-ikki savol beraman.\n\n"
                "Avvalo: turk tilini nima maqsadda o'rganmoqchisiz — ish, sayohat, "
                "imtihon yoki shaxsiy qiziqish uchunmi?"
            ),
        )

        return redirect('messenger:ai_room', room_id=room.id)


def _safe_next(request, fallback):
    """`next` faqat shu saytning ichki manzili bo'lsa qabul qilinadi.

    Aks holda tashqi saytga ochiq redirect bo'lib qolardi.
    """
    candidate = request.POST.get('next') or request.GET.get('next')
    if candidate and url_has_allowed_host_and_scheme(
        candidate,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return candidate
    return fallback


class SettingsSectionMixin(LoginRequiredMixin):
    """Sozlamalar bo'limlari uchun umumiy kontekst.

    Har bo'lim alohida sahifa; `settings_section` chap navigatsiyada
    qaysi element faol ekanini belgilaydi.
    """

    settings_section = None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['active_nav'] = 'settings'
        context['settings_section'] = self.settings_section
        return context


class SettingsAccountView(SettingsSectionMixin, AccountV1Mixin, UpdateView):
    """Hisob — shaxsiy ma'lumotlar, avatar, parol va ko'rinish."""

    model = CustomUser
    template_name = 'users/settings/account.html'
    frontend_v1_template = 'frontend_v1/settings_account.html'
    frontend_v1_title = 'Hisob'
    form_class = ProfileFieldsForm
    settings_section = 'account'

    def get_object(self, queryset=None):
        return self.request.user

    def get_success_url(self):
        return _safe_next(self.request, reverse_lazy('settings_account'))

    def form_valid(self, form):
        response = super().form_valid(form)
        if response.status_code == 302:
            messages.success(self.request, "Profil ma'lumotlari muvaffaqiyatli yangilandi.")
        return response

    def form_invalid(self, form):
        messages.error(self.request, "Xatolik yuz berdi. Iltimos, barcha maydonlarni tekshiring.")
        return super().form_invalid(form)


class SettingsBillingView(SettingsSectionMixin, SettingsV1Mixin, TemplateView):
    """To'lov — tarif va unga bog'liq AI foydalanish limiti."""

    template_name = 'users/settings/billing.html'
    frontend_v1_template = 'frontend_v1/settings_billing.html'
    frontend_v1_title = 'To‘lov'
    settings_section = 'billing'

    def get_context_data(self, **kwargs):
        from aicontrol.service import build_usage_panel

        context = super().get_context_data(**kwargs)
        context['ai_usage'] = build_usage_panel(self.request.user, read_only=True)
        return context


class SettingsCapabilitiesView(SettingsSectionMixin, SettingsV1Mixin, TemplateView):
    """Imkoniyatlar — AzureAI ohangi, modeli va web qidiruv rejimi."""

    template_name = 'users/settings/capabilities.html'
    frontend_v1_template = 'frontend_v1/settings_capabilities.html'
    frontend_v1_title = 'Imkoniyatlar'
    settings_section = 'capabilities'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tone_choices'] = CustomUser.AI_TONE_CHOICES
        context['model_choices'] = CustomUser.effective_ai_model_choices()
        context['web_search_choices'] = CustomUser.effective_ai_web_search_effort_choices()
        context['ai_free_tier_mode'] = bool(getattr(settings, 'AI_FREE_TIER_MODE', False))
        return context

class AvatarUpdateView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        user = request.user
        if 'avatar' in request.FILES:
            avatar_file = request.FILES['avatar']
            # Baytlar bo'yicha tekshiruv: `user.save()` yo'lida model field
            # validatorlari ishga tushmaydi (A0b).
            try:
                validate_upload(avatar_file, profile='image', field_label='Profil rasmi')
            except ValidationError as exc:
                messages.error(request, exc.messages[0])
                return redirect(_safe_next(request, 'settings_account'))
            old_avatar_name = user.avatar.name if user.avatar else None

            # Cache muammosini oldini olish uchun har safar yangi, unikal fayl nomi beramiz.
            ext = os.path.splitext(avatar_file.name)[1].lower() or '.jpg'
            avatar_file.name = f'user_{user.id}_{uuid.uuid4().hex}{ext}'

            user.avatar = avatar_file
            user.save(update_fields=['avatar'])

            # Yangi avatar saqlangandan keyin eski faylni tozalash (agar mavjud bo'lsa)
            if old_avatar_name and old_avatar_name != user.avatar.name:
                user.avatar.storage.delete(old_avatar_name)

            messages.success(request, "Profil rasmi muvaffaqiyatli yangilandi.")
        else:
            messages.error(request, "Rasm tanlanmadi.")
        # Profil sahifasidan yuklansa o'sha yerga qaytadi.
        return redirect(_safe_next(request, 'settings_account'))

class AIToneUpdateView(LoginRequiredMixin, SettingsWriteGuard, View):
    """Update only the AI tone preference for the AzureAI assistant."""
    settings_action = 'ai_tone'

    def post(self, request, *args, **kwargs):
        tone = (request.POST.get('ai_tone') or '').strip()
        valid_tones = {choice for choice, _ in CustomUser.AI_TONE_CHOICES}
        wants_json = (
            request.headers.get("x-requested-with") == "XMLHttpRequest"
            or "application/json" in request.headers.get("accept", "")
        )

        if tone not in valid_tones:
            if wants_json:
                return JsonResponse({"status": "error", "message": "Noto'g'ri uslub tanlandi."}, status=400)
            messages.error(request, "Noto'g'ri uslub tanlandi.")
            return redirect('settings_capabilities')

        if save_ai_preference(request.user, 'ai_tone', tone):
            messages.success(request, "AzureAI uslubi yangilandi.")
        if wants_json:
            label = dict(CustomUser.AI_TONE_CHOICES).get(tone, tone)
            return JsonResponse({"status": "success", "ai_tone": tone, "label": label})
        return redirect('settings_capabilities')


class AIModelUpdateView(LoginRequiredMixin, SettingsWriteGuard, View):
    """Update only the Gemini model preference for the AzureAI assistant."""
    settings_action = 'ai_model'

    def post(self, request, *args, **kwargs):
        model = (request.POST.get('ai_model') or '').strip()
        model_choices = CustomUser.effective_ai_model_choices()
        valid_models = {choice for choice, _ in model_choices}
        wants_json = (
            request.headers.get("x-requested-with") == "XMLHttpRequest"
            or "application/json" in request.headers.get("accept", "")
        )

        if model not in valid_models:
            if wants_json:
                return JsonResponse({"status": "error", "message": "Noto'g'ri model tanlandi."}, status=400)
            return HttpResponseBadRequest("Noto'g'ri model tanlandi.")

        if save_ai_preference(request.user, 'ai_model', model):
            messages.success(request, "AzureAI modeli yangilandi.")
        if wants_json:
            label = dict(model_choices).get(model, model)
            return JsonResponse({"status": "success", "ai_model": model, "label": label})
        return redirect('settings_capabilities')


class AISkillUpdateView(LoginRequiredMixin, View):
    """Update only the AzureAI skill preference."""

    def post(self, request, *args, **kwargs):
        skill = (request.POST.get('ai_skill') or '').strip()
        skill_choices = CustomUser.effective_ai_skill_choices()
        valid_skills = {choice for choice, _ in skill_choices}
        wants_json = (
            request.headers.get("x-requested-with") == "XMLHttpRequest"
            or "application/json" in request.headers.get("accept", "")
        )

        if skill not in valid_skills:
            if wants_json:
                return JsonResponse({"status": "error", "message": "Noto'g'ri skill tanlandi."}, status=400)
            return HttpResponseBadRequest("Noto'g'ri skill tanlandi.")

        if request.user.ai_skill != skill:
            request.user.ai_skill = skill
            request.user.save(update_fields=['ai_skill'])
            messages.success(request, "AzureAI skilli yangilandi.")
        if wants_json:
            label = dict(skill_choices).get(skill, skill)
            return JsonResponse({"status": "success", "ai_skill": skill, "label": label})
        return redirect('settings_capabilities')


class AIWebSearchEffortUpdateView(LoginRequiredMixin, SettingsWriteGuard, View):
    """Update only the AzureAI web-search effort preference."""
    settings_action = 'ai_web_search_effort'

    def post(self, request, *args, **kwargs):
        effort = (request.POST.get('ai_web_search_effort') or '').strip()
        effort_choices = CustomUser.effective_ai_web_search_effort_choices()
        valid_efforts = {choice for choice, _ in effort_choices}
        wants_json = (
            request.headers.get("x-requested-with") == "XMLHttpRequest"
            or "application/json" in request.headers.get("accept", "")
        )

        if effort not in valid_efforts:
            if wants_json:
                return JsonResponse({"status": "error", "message": "Noto'g'ri qidiruv rejimi tanlandi."}, status=400)
            return HttpResponseBadRequest("Noto'g'ri qidiruv rejimi tanlandi.")

        if save_ai_preference(request.user, 'ai_web_search_effort', effort):
            messages.success(request, "AzureAI web qidiruv rejimi yangilandi.")
        if wants_json:
            label = dict(effort_choices).get(effort, effort)
            return JsonResponse({"status": "success", "ai_web_search_effort": effort, "label": label})
        return redirect('settings_capabilities')


class AIMemoryToggleView(LoginRequiredMixin, SettingsWriteGuard, View):
    """Toggle the user's AI long-term memory on/off."""
    settings_action = 'ai_memory_enabled'

    def post(self, request, *args, **kwargs):
        raw = (request.POST.get('ai_memory_enabled') or '').strip().lower()
        enabled = raw in {'1', 'true', 'on', 'yes'}
        wants_json = (
            request.headers.get("x-requested-with") == "XMLHttpRequest"
            or "application/json" in request.headers.get("accept", "")
        )

        if save_ai_preference(request.user, 'ai_memory_enabled', enabled):
            label = "yoqildi" if enabled else "o'chirildi"
            messages.success(request, f"AzureAI xotirasi {label}.")
        if wants_json:
            return JsonResponse({"status": "success", "ai_memory_enabled": enabled})
        return redirect('settings_privacy')


class AIMemoryListView(SettingsSectionMixin, SettingsV1Mixin, TemplateView):
    """Maxfiylik — AzureAI xotirasi.

    Avval alohida `/users/settings/ai-memory/` sahifasi edi; endi sozlamalar
    shell'ining Maxfiylik bo'limi. Eski URL shu yerga redirect qiladi.
    """

    template_name = 'users/settings/privacy.html'
    frontend_v1_template = 'frontend_v1/settings_privacy.html'
    frontend_v1_title = 'Maxfiylik'
    settings_section = 'privacy'

    def get_context_data(self, **kwargs):
        from messenger.models import AIMemoryFact, AIMemoryTrace, AILongTermMemory
        from ai.memory.repository import MemoryRepository

        context = super().get_context_data(**kwargs)
        user = self.request.user

        maintenance_report = MemoryRepository().maintain_user_memory(user=user)

        facts = list(
            AIMemoryFact.objects.filter(user=user, status=AIMemoryFact.STATUS_ACTIVE)
            .annotate(
                trace_count=Count("trace_events"),
                retrieval_count=Count(
                    "trace_events",
                    filter=Q(trace_events__event_type=AIMemoryTrace.EVENT_RETRIEVED),
                ),
            )
            .order_by('-updated_at')
        )
        fact_ids = [fact.id for fact in facts]
        latest_traces = {}
        trace_map: dict[int, list] = {}
        if fact_ids:
            traces = (
                AIMemoryTrace.objects.filter(user=user, fact_id__in=fact_ids)
                .order_by('fact_id', '-created_at')
            )
            for trace in traces:
                latest_traces.setdefault(trace.fact_id, trace)
                trace_map.setdefault(trace.fact_id, [])
                if len(trace_map[trace.fact_id]) < 3:
                    trace_map[trace.fact_id].append(trace)
        for fact in facts:
            fact.latest_trace = latest_traces.get(fact.id)
            fact.trace_items = trace_map.get(fact.id, [])
            fact.confidence_percent = round(max(0.0, min(float(fact.confidence or 0.0), 1.0)) * 100)
            fact.age_days = max(0, (timezone.now() - fact.created_at).days)
            fact.last_used_label = fact.last_used_at.strftime("%d-%b, %H:%M") if fact.last_used_at else "Hali ishlatilmagan"

        grouped: dict[str, list] = {}
        for fact in facts:
            grouped.setdefault(fact.category, []).append(fact)

        category_order = [
            AIMemoryFact.CATEGORY_PROFILE,
            AIMemoryFact.CATEGORY_LEARNING_GOAL,
            AIMemoryFact.CATEGORY_PREFERENCE,
            AIMemoryFact.CATEGORY_WEAK_TOPIC,
            AIMemoryFact.CATEGORY_SCHEDULE,
            AIMemoryFact.CATEGORY_OTHER,
        ]
        category_labels = dict(AIMemoryFact.CATEGORY_CHOICES)
        category_icons = {
            AIMemoryFact.CATEGORY_PROFILE: 'person-badge',
            AIMemoryFact.CATEGORY_LEARNING_GOAL: 'flag',
            AIMemoryFact.CATEGORY_PREFERENCE: 'sliders',
            AIMemoryFact.CATEGORY_WEAK_TOPIC: 'exclamation-triangle',
            AIMemoryFact.CATEGORY_SCHEDULE: 'calendar2-week',
            AIMemoryFact.CATEGORY_OTHER: 'bookmark',
        }

        context['memory_groups'] = [
            {
                'category': cat,
                'label': category_labels.get(cat, cat),
                'icon': category_icons.get(cat, 'bookmark'),
                'facts': grouped.get(cat, []),
            }
            for cat in category_order
            if grouped.get(cat)
        ]
        context['memory_total'] = len(facts)
        context['ai_memory_enabled'] = user.ai_memory_enabled
        status_counts = {
            row["status"]: row["total"]
            for row in AIMemoryFact.objects.filter(user=user).values("status").annotate(total=Count("id"))
        }
        trace_counts = {
            row["event_type"]: row["total"]
            for row in AIMemoryTrace.objects.filter(user=user).values("event_type").annotate(total=Count("id"))
        }
        context['memory_report'] = {
            "active": status_counts.get(AIMemoryFact.STATUS_ACTIVE, 0),
            "archived": status_counts.get(AIMemoryFact.STATUS_ARCHIVED, 0),
            "rejected": status_counts.get(AIMemoryFact.STATUS_REJECTED, 0),
            "saved": trace_counts.get(AIMemoryTrace.EVENT_SAVED, 0),
            "retrieved": trace_counts.get(AIMemoryTrace.EVENT_RETRIEVED, 0),
            "unused": sum(1 for fact in facts if not fact.last_used_at),
            "decayed": maintenance_report["decayed"],
            "auto_archived": maintenance_report["archived"],
        }
        context['recent_memory_traces'] = list(
            AIMemoryTrace.objects.filter(user=user)
            .select_related("fact")
            .order_by("-created_at")[:12]
        )
        legacy = AILongTermMemory.objects.filter(user=user).first()
        context['legacy_memory_text'] = (legacy.learned_facts or '').strip() if legacy else ''
        if self.frontend_v1_enabled:
            context['memory_revision_facts'] = facts
        return context


class AIMemoryArchiveView(LoginRequiredMixin, SettingsWriteGuard, View):
    """Soft-delete (archive) a single fact owned by the current user."""
    settings_action = 'archive'

    def post(self, request, fact_id, *args, **kwargs):
        from ai.memory.repository import MemoryRepository

        wants_json = (
            request.headers.get("x-requested-with") == "XMLHttpRequest"
            or "application/json" in request.headers.get("accept", "")
        )
        archived = MemoryRepository().archive_one(user=request.user, fact_id=fact_id)
        if archived:
            messages.success(request, "Xotira yozuvi o'chirildi.")
        else:
            messages.info(request, "Yozuv topilmadi yoki allaqachon arxivlangan.")
        if wants_json:
            return JsonResponse({"status": "success" if archived else "noop"})
        return redirect('settings_privacy')


class AIMemoryRejectView(LoginRequiredMixin, SettingsWriteGuard, View):
    """Mark a memory fact as incorrect so it is no longer used by AI."""
    settings_action = 'reject'

    def post(self, request, fact_id, *args, **kwargs):
        from ai.memory.repository import MemoryRepository

        wants_json = (
            request.headers.get("x-requested-with") == "XMLHttpRequest"
            or "application/json" in request.headers.get("accept", "")
        )
        rejected = MemoryRepository().reject_one(user=request.user, fact_id=fact_id)
        if rejected:
            messages.success(request, "Xotira yozuvi noto'g'ri deb belgilandi.")
        else:
            messages.info(request, "Yozuv topilmadi yoki allaqachon faol emas.")
        if wants_json:
            return JsonResponse({"status": "success" if rejected else "noop"})
        return redirect('settings_privacy')


class AIMemoryClearAllView(LoginRequiredMixin, SettingsWriteGuard, View):
    """Archive every active fact for the current user and clear legacy memory."""
    settings_action = 'clear'

    def post(self, request, *args, **kwargs):
        from ai.memory.repository import MemoryRepository

        wants_json = (
            request.headers.get("x-requested-with") == "XMLHttpRequest"
            or "application/json" in request.headers.get("accept", "")
        )
        snapshot = getattr(request, '_settings_memory_snapshot', None)
        archived_count = MemoryRepository().archive_all_for_user(
            user=request.user, clear_legacy=True,
            confirmed_fact_ids=snapshot['fact_ids'] if snapshot is not None else None,
            confirmed_legacy_ids=snapshot['legacy_ids'] if snapshot is not None else None,
        )
        messages.success(request, "Ko‘rsatilgan xotira tozalandi. Keyin kelgan faktlar saqlanadi." if snapshot is not None else "AzureAI xotirasi to'liq tozalandi.")
        if wants_json:
            return JsonResponse({"status": "success", "archived": archived_count})
        return redirect('settings_privacy')


class PasswordUpdateView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        from django.contrib.auth.password_validation import validate_password
        from django.core.exceptions import ValidationError

        from users import auth_abuse

        user = request.user
        old_pass = request.POST.get('old_password')
        new_pass1 = request.POST.get('new_password1')
        new_pass2 = request.POST.get('new_password2')

        # Joriy parolni taxmin qilish ham login taxmini (PUB1.4c): ochiq qolgan
        # sessiyadan parolni cheksiz sinab bo'lmaydi.
        decision = auth_abuse.password_change_blocked(user)
        if not decision.allowed:
            messages.error(request, decision.message)
            return redirect('settings_account')
        if not user.check_password(old_pass):
            auth_abuse.record_password_change_failure(user)
            messages.error(request, "Joriy parol noto'g'ri.")
            return redirect('settings_account')
        auth_abuse.record_password_change_success(user)
        if new_pass1 != new_pass2:
            messages.error(request, "Yangi parollar mos kelmadi.")
            return redirect('settings_account')

        try:
            validate_password(new_pass1, user)
        except ValidationError as e:
            messages.error(request, f"Parol juda oddiy: {' '.join(e.messages)}")
            return redirect('settings_account')

        user.set_password(new_pass1)
        # Faqat parol yoziladi. `user.save()` argumentsiz butun qatorni
        # yozardi, ya'ni parol o'zgartirilayotgan lahzada boshqa yo'l bergan
        # XP (`users/xp.py::award_xp`) eskirgan nusxa bilan bosib ketilishi
        # mumkin edi.
        user.save(update_fields=["password"])
        update_session_auth_hash(request, user)
        messages.success(request, "Parol muvaffaqiyatli o'zgartirildi.")
        return redirect('settings_account')

    def form_valid(self, form):
        messages.success(self.request, "Profil ma'lumotlari yordamida muvaffaqiyatli yangilandi.")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Xatolik yuz berdi. Iltimos, barcha maydonlarni tekshiring.")
        return super().form_invalid(form)


def build_student_enrollments(user, today=None):
    """O'quvchining enrollmentlarini progress/status metadata bilan tuzadi.

    Dashboard va "Mening kurslarim" sahifalari ulashadi. Har enrollment'ga
    `dashboard_*` atributlari qo'shiladi (progress %, status tone, days left).
    Ro'yxat status (active → pending → frozen → expired) va so'nggi qo'shilish
    bo'yicha saralanadi.
    """
    today = today or timezone.localdate()

    enrollments = list(
        user.enrollments.select_related(
            'cohort',
            'cohort__course',
            'cohort__course__instructor',
            'plan',
        ).annotate(
            total_lessons_count=Count('cohort__course__modules__lessons', distinct=True),
            completed_attendance_count=Count(
                'attendance__lesson',
                filter=Q(attendance__status__in=[Attendance.STATUS_PRESENT, Attendance.STATUS_PARTIAL]),
                distinct=True,
            ),
            completed_progress_count=Count(
                'lesson_progress',
                filter=Q(lesson_progress__is_completed=True),
                distinct=True,
            ),
        )
    )

    status_priority = {'active': 0, 'pending': 1, 'frozen': 2, 'expired': 3}
    enrollments.sort(
        key=lambda item: (
            status_priority.get(item.get_effective_status(today=today), 9),
            -item.joined_at.timestamp(),
        )
    )

    for enrollment in enrollments:
        effective_status = enrollment.get_effective_status(today=today)
        total_lessons = enrollment.total_lessons_count or 0
        completed_lessons = max(
            enrollment.completed_attendance_count or 0,
            enrollment.completed_progress_count or 0,
        )
        enrollment.dashboard_total_lessons = total_lessons
        enrollment.dashboard_completed_lessons = completed_lessons
        enrollment.dashboard_progress = (
            int(round((completed_lessons / total_lessons) * 100))
            if total_lessons
            else 0
        )
        enrollment.dashboard_effective_status = effective_status
        enrollment.dashboard_status_label = enrollment.get_effective_status_display(today=today)
        enrollment.dashboard_status_tone = {
            'active': 'success',
            'pending': 'warning',
            'expired': 'danger',
            'frozen': 'secondary',
        }.get(effective_status, 'secondary')
        enrollment.dashboard_days_left = None
        if enrollment.next_payment_deadline:
            enrollment.dashboard_days_left = (
                enrollment.next_payment_deadline - today
            ).days

    return enrollments


class DashboardView(LoginRequiredMixin, FrontendV1Mixin, TemplateView):
    template_name = 'users/dashboard.html'
    frontend_v1_template = 'frontend_v1/dashboard.html'
    frontend_v1_title = 'Bosh sahifa'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['active_nav'] = 'dashboard'
        today = timezone.localdate()

        enrollments = build_student_enrollments(user, today)
        context['active_enrollments'] = enrollments
        active_enrollment_qs = user.enrollments.filter(enrollment_active_access_q())
        context['active_courses_count'] = active_enrollment_qs.count()

        # Dashboard metriclar: o'tilgan darslar soni attendance va LMS lesson progress asosida hisoblanadi.
        attendance_lessons_count = Attendance.objects.filter(
            enrollment__student=user,
            status__in=[Attendance.STATUS_PRESENT, Attendance.STATUS_PARTIAL],
        ).values('lesson_id').distinct().count()
        progress_lessons_count = user.enrollments.filter(enrollment_active_access_q()).aggregate(
            total=Count(
                'lesson_progress',
                filter=Q(lesson_progress__is_completed=True),
                distinct=True,
            )
        )['total'] or 0
        passed_lessons_count = max(attendance_lessons_count, progress_lessons_count)
        context['completed_lessons_count'] = passed_lessons_count
        context['completed_lessons'] = passed_lessons_count
        context['average_progress'] = passed_lessons_count
        context['total_hours'] = passed_lessons_count * 2
        from aicontrol.service import build_usage_panel
        context['ai_usage'] = build_usage_panel(user, read_only=True)
        context['study_hours'] = context['total_hours']
        context['xp_points'] = user.total_xp if hasattr(user, 'total_xp') else 0
        from users.streak import streak_snapshot
        streak = streak_snapshot(user)
        context['streak'] = streak
        context['streak_days'] = streak['current']

        context['achievements_count'] = EarnedBadge.objects.filter(student=user).count()
        context['certificates_count'] = CourseCertificate.objects.filter(student=user).count()
        context.update(get_cohort_leaderboard_context(user))

        profile_checks = [
            bool(user.first_name),
            bool(user.last_name),
            bool(user.phone_number),
            bool(user.avatar),
            bool(user.bio),
        ]
        context['profile_completion'] = int(round((sum(profile_checks) / len(profile_checks)) * 100))

        context['primary_enrollment'] = next(
            (item for item in enrollments if item.dashboard_effective_status == Enrollment.STATUS_ACTIVE),
            enrollments[0] if enrollments else None,
        )
        active_dashboard_enrollments = [
            item for item in enrollments if item.dashboard_effective_status == Enrollment.STATUS_ACTIVE
        ]
        context['active_dashboard_enrollments'] = active_dashboard_enrollments
        # `primary_enrollment` faol bo'lmasligi ham mumkin (yuqoridagi
        # `enrollments[0]` zaxirasi). «Darsni davom ettirish» esa faqat faol
        # obunada ishlaydi — aks holda `course_study` uni rad etib, to'lovi
        # tasdiq kutayotgan odamga «obuna bo'lmagansiz» deb aytardi.
        context['resume_enrollment'] = (
            active_dashboard_enrollments[0] if active_dashboard_enrollments else None
        )
        context['current_plan'] = (
            context['primary_enrollment'].active_plan()
            if context['primary_enrollment'] and context['primary_enrollment'].plan_id
            else next((item.active_plan() for item in enrollments if item.plan_id), None)
        )

        enrolled_course_ids = {item.cohort.course_id for item in enrollments}
        context['recommended_courses'] = (
            Course.objects.filter(is_active=True)
            .exclude(id__in=enrolled_course_ids)
            .select_related('instructor')
            .annotate(
                annotated_lessons_count=Count('modules__lessons', distinct=True),
                annotated_students_count=Count(
                    'cohorts__members',
                    filter=enrollment_active_access_q(prefix='cohorts__members__'),
                    distinct=True,
                ),
            )
            .order_by('-annotated_students_count', '-created_at')[:3]
        )

        return context


class MyCoursesView(LoginRequiredMixin, FrontendV1Mixin, TemplateView):
    """App-shell ichidagi "Mening kurslarim" — o'quvchi yozilgan kurslar.

    Public `/courses/` katalogidan farqli: bu app-shell oqimida qoladi va
    faqat foydalanuvchi enrollmentlarini progress bilan ko'rsatadi.
    """
    template_name = 'users/my_courses.html'
    frontend_v1_template = 'frontend_v1/courses.html'
    frontend_v1_title = 'Kurslarim'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['active_nav'] = 'my_courses'

        enrollments = build_student_enrollments(user)
        context['enrollments'] = enrollments
        context['count_all'] = len(enrollments)
        context['count_active'] = sum(
            1 for e in enrollments if e.dashboard_effective_status == Enrollment.STATUS_ACTIVE
        )
        context['count_completed'] = sum(1 for e in enrollments if e.dashboard_progress >= 100)
        return context


def _build_telegram_link_context(user):
    """Telegram-bot ulash uchun deep-link va holat ma'lumotlari."""
    if user.telegram_id:
        return {
            'telegram_linked': True,
            'telegram_username': user.telegram_username,
        }

    # Qisqa, muddatli va bir martalik token. Imzolangan `user.id` ning
    # base64'i ikki sababdan yaroqsiz edi: muddati yo'q edi (havola sizib
    # chiqsa abadiy ishlardi) va `user.id >= 10000` da Telegram'ning 64
    # belgilik `start` chegarasidan oshib ketardi.
    from users.models import TelegramLinkToken

    token = TelegramLinkToken.issue(user).token

    bot_username = (getattr(settings, 'BOT_USERNAME', '') or 'lmsazurebot').strip('@')
    return {
        'telegram_linked': False,
        'telegram_bot_link': f"https://t.me/{bot_username}?start={token}",
    }


def get_cohort_leaderboard_context(user, cohort_id=None):
    context = {
        'leaderboard_cohort': None,
        'leaderboard_cohort_choices': [],
        'selected_leaderboard_cohort_id': None,
        'leaderboard_top': [],
        'leaderboard_my_row': None,
    }

    active_enrollments = list(
        user.enrollments.filter(enrollment_active_access_q())
        .select_related('cohort')
        .order_by('-joined_at', '-id')
    )
    context['leaderboard_cohort_choices'] = active_enrollments
    current_active_enrollment = next(
        (item for item in active_enrollments if item.cohort_id == cohort_id),
        active_enrollments[0] if active_enrollments else None,
    )
    context['selected_leaderboard_cohort_id'] = (
        current_active_enrollment.cohort_id if current_active_enrollment else None
    )
    context['leaderboard_cohort'] = current_active_enrollment.cohort if current_active_enrollment else None

    if not current_active_enrollment:
        return context

    leaderboard_qs = list(
        Enrollment.objects.filter(
            enrollment_active_access_q(),
            cohort=current_active_enrollment.cohort,
        )
        .select_related('student', 'student__streak')
        .prefetch_related(
            Prefetch(
                'lesson_progress',
                queryset=LessonProgress.objects.filter(is_completed=True).select_related('lesson'),
            ),
            Prefetch(
                'attendance_set',
                queryset=Attendance.objects.select_related('lesson'),
            ),
        )
    )

    def cohort_score(enrollment):
        lesson_scores = {}

        for progress in enrollment.lesson_progress.all():
            if not progress.is_completed:
                continue
            lesson_scores[progress.lesson_id] = max(
                lesson_scores.get(progress.lesson_id, 0),
                progress.lesson.xp_reward,
            )

        for attendance in enrollment.attendance_set.all():
            lesson_scores[attendance.lesson_id] = max(
                lesson_scores.get(attendance.lesson_id, 0),
                attendance.xp_awarded,
            )

        return sum(lesson_scores.values())

    leaderboard_rows = []
    for enrollment in leaderboard_qs:
        leaderboard_rows.append(
            {
                'student': enrollment.student,
                'cohort_score': cohort_score(enrollment),
                'is_me': enrollment.student_id == user.id,
                'joined_at': enrollment.joined_at,
                'student_id': enrollment.student_id,
            }
        )

    leaderboard_rows.sort(
        key=lambda row: (
            -row['cohort_score'],
            row['joined_at'],
            row['student_id'],
        )
    )

    for rank, row in enumerate(leaderboard_rows, start=1):
        row = {
            'rank': rank,
            'student': row['student'],
            'cohort_score': row['cohort_score'],
            'is_me': row['is_me'],
        }
        if rank <= 10:
            context['leaderboard_top'].append(row)
        if row['is_me']:
            context['leaderboard_my_row'] = row
        if rank > 10 and context['leaderboard_my_row']:
            break

    return context


class LeaderboardView(LoginRequiredMixin, RecordsV1Mixin, TemplateView):
    template_name = 'users/leaderboard.html'
    frontend_v1_template = 'frontend_v1/records/leaderboard.html'
    frontend_v1_title = 'Reyting'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['active_nav'] = 'leaderboard'
        try:
            selected_cohort_id = int(self.request.GET.get('cohort', '') or 0)
        except (TypeError, ValueError):
            selected_cohort_id = None
        context.update(get_cohort_leaderboard_context(self.request.user, selected_cohort_id))
        return context


class NotificationCenterView(LoginRequiredMixin, RecordsV1Mixin, TemplateView):
    template_name = "users/notifications.html"
    frontend_v1_template = 'frontend_v1/records/notifications.html'
    frontend_v1_title = 'Bildirishnomalar'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        all_notifications = Notification.objects.filter(recipient=self.request.user).order_by("-created_at")
        context["active_nav"] = "notifications"
        context["unread_notifications"] = all_notifications.filter(is_read=False)
        context["read_notifications"] = all_notifications.filter(is_read=True)[:50]
        return context


class NotificationOpenView(LoginRequiredMixin, View):
    def get(self, request, notification_id):
        notification = get_object_or_404(Notification, id=notification_id, recipient=request.user)
        return redirect(notification_target(request, notification.url) or "notifications")

    def post(self, request, notification_id):
        notification = get_object_or_404(Notification, id=notification_id, recipient=request.user)
        notification.mark_read()
        if request.POST.get("open_target") == "1":
            return redirect(notification_target(request, notification.url) or "notifications")
        return redirect(notification_return(request, notification.pk))


class NotificationReadAllView(LoginRequiredMixin, View):
    def post(self, request):
        Notification.objects.filter(recipient=request.user, is_read=False).update(
            is_read=True,
            read_at=timezone.now(),
        )
        if request.POST.get('frontend_v1') == 'records':
            return redirect(notification_return(request))
        return redirect("notifications")


class HelpCenterView(LoginRequiredMixin, RecordsV1Mixin, TemplateView):
    template_name = "users/help_center.html"
    frontend_v1_template = 'frontend_v1/records/help.html'
    frontend_v1_title = 'Yordam markazi'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["active_nav"] = "help_center"
        # Faqat o'qiladi: yo'q sahifa yaratilmaydi, shablon bo'sh holatni ko'rsatadi (PUB1.0e).
        # Maxfiylik va shartlar — amaldagi tasdiqlangan versiya (PUB1.5a).
        from frontend import legal_revisions

        context["page_faq"] = LegalPage.published(LegalPage.PAGE_FAQ)
        for page_type in legal_revisions.KINDS:
            context[f"page_{page_type}"] = legal_revisions.effective_revision(page_type)
        return context


class UserProfileView(LoginRequiredMixin, AccountV1Mixin, UpdateView):
    """Profil — ko'rish sahifasi, ism/telefon/bio esa joyida tahrirlanadi.

    Tahrirlash boshqa sahifaga olib o'tmaydi: forma shu sahifada ochiladi.
    Sozlamalar > Hisob bilan bitta `ProfileFieldsForm` ishlatiladi, shuning
    uchun ikki yuzada ikki xil validatsiya bo'lmaydi.
    """

    model = CustomUser
    template_name = 'users/profile.html'
    frontend_v1_template = 'frontend_v1/profile.html'
    frontend_v1_title = 'Profil'
    form_class = ProfileFieldsForm
    success_url = reverse_lazy('profile')

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        response = super().form_valid(form)
        if response.status_code == 302:
            messages.success(self.request, "Profil ma'lumotlari saqlandi.")
        return response

    def form_invalid(self, form):
        messages.error(self.request, "Ma'lumotlarda xatolik bor. Iltimos tekshiring.")
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        current_plan_enrollment = (
            user.enrollments.filter(enrollment_active_access_q(), plan__isnull=False)
            .select_related('plan')
            .order_by('-joined_at')
            .first()
        )
        if not current_plan_enrollment:
            current_plan_enrollment = (
                user.enrollments.filter(plan__isnull=False)
                .select_related('plan')
                .order_by('-joined_at')
                .first()
            )
        context['active_nav'] = 'profile'
        context['earned_badges'] = EarnedBadge.objects.filter(student=user).order_by('-earned_at')
        context['course_certificates'] = CourseCertificate.objects.filter(student=user).order_by('-issued_at')
        context['current_plan'] = current_plan_enrollment.active_plan() if current_plan_enrollment else None

        passed_lessons_count = Attendance.objects.filter(
            enrollment__student=user,
            status__in=[Attendance.STATUS_PRESENT, Attendance.STATUS_PARTIAL],
        ).count()
        context['total_hours'] = passed_lessons_count * 2
        context.update(_build_telegram_link_context(user))
        return context


class AttendanceCalendarView(LoginRequiredMixin, RecordsV1Mixin, TemplateView):
    template_name = 'users/attendance_calendar.html'
    frontend_v1_template = 'frontend_v1/records/attendance.html'
    frontend_v1_title = 'Davomat'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['active_nav'] = 'attendance_calendar'
        context['weekday_labels'] = ['Du', 'Se', 'Cho', 'Pa', 'Ju', 'Sha', 'Ya']

        today = timezone.localdate()
        try:
            year = int(self.request.GET.get('year', today.year))
            month = int(self.request.GET.get('month', today.month))
            datetime.date(year, month, 1)
        except (ValueError, TypeError, OverflowError):
            year = today.year
            month = today.month

        selected_month = datetime.date(year, month, 1)
        prev_month = (selected_month - datetime.timedelta(days=1)).replace(day=1) if (year, month) > (1, 1) else None
        next_month = (selected_month.replace(day=28) + datetime.timedelta(days=4)).replace(day=1) if (year, month) < (9999, 12) else None

        active_enrollments = list(
            user.enrollments.filter(enrollment_active_access_q())
            .select_related('cohort', 'cohort__course', 'plan')
            .order_by('-joined_at', '-id')
        )
        try:
            selected_cohort_id = int(self.request.GET.get('cohort', '') or 0)
        except (TypeError, ValueError):
            selected_cohort_id = 0

        selected_enrollment = next(
            (item for item in active_enrollments if item.cohort_id == selected_cohort_id),
            active_enrollments[0] if active_enrollments else None,
        )
        if selected_enrollment:
            selected_cohort_id = selected_enrollment.cohort_id

        context['selected_month'] = selected_month
        context['prev_month'] = prev_month
        context['next_month'] = next_month
        context['attendance_cohort_choices'] = active_enrollments
        context['selected_attendance_cohort_id'] = selected_cohort_id or None
        context['attendance_cohort'] = selected_enrollment.cohort if selected_enrollment else None
        raw_weeks = calendar.Calendar(firstweekday=0).monthdayscalendar(year, month)
        context['calendar_weeks'] = [[{'day': day, 'status': None} for day in week] for week in raw_weeks]
        context['attendance_day_status'] = {}
        context['attendance_summary'] = {'present': 0, 'partial': 0, 'absent': 0}

        if not selected_enrollment:
            return context

        records = Attendance.objects.filter(
            enrollment=selected_enrollment,
            date__year=year,
            date__month=month,
        ).order_by('date')

        day_status = {}
        for item in records:
            day = item.date.day
            current = day_status.get(day)
            if current == Attendance.STATUS_PRESENT:
                continue
            if item.status == Attendance.STATUS_PRESENT:
                day_status[day] = Attendance.STATUS_PRESENT
            elif item.status == Attendance.STATUS_PARTIAL:
                day_status[day] = Attendance.STATUS_PARTIAL
            elif current is None:
                day_status[day] = Attendance.STATUS_ABSENT

        for status in day_status.values():
            context['attendance_summary'][status] += 1

        context['attendance_day_status'] = day_status
        context['calendar_weeks'] = [
            [
                {'day': day, 'status': day_status.get(day) if day else None}
                for day in week
            ]
            for week in raw_weeks
        ]
        return context


class AttendanceManageView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = 'users/attendance_manage.html'

    def test_func(self):
        user = self.request.user
        return user.is_staff or user.is_superuser

    def get_allowed_cohorts(self):
        # Scope canonical: `core.access.teacher_cohort_queryset()` — teacher
        # paneli va Telegram adapteri ham aynan shuni iste'mol qiladi (A0b).
        from core.access import teacher_cohort_queryset

        return (
            teacher_cohort_queryset(self.request.user)
            .filter(is_active=True)
            .select_related('course')
            .order_by('name')
        )

    def _safe_int(self, value):
        try:
            return int(value)
        except (TypeError, ValueError):
            return None

    def build_context(self):
        context = {
            'active_nav': 'teacher_attendance',
        }

        cohorts = self.get_allowed_cohorts()
        context['cohorts'] = cohorts

        selected_cohort_id = self._safe_int(self.request.GET.get('cohort_id'))
        selected_lesson_id = self._safe_int(self.request.GET.get('lesson_id'))
        selected_date_raw = self.request.GET.get('date')

        selected_cohort = cohorts.filter(id=selected_cohort_id).first() if selected_cohort_id else cohorts.first()
        context['selected_cohort'] = selected_cohort

        lessons = Lesson.objects.none()
        members = Enrollment.objects.none()
        selected_lesson = None
        selected_date = timezone.localdate()

        if selected_date_raw:
            try:
                selected_date = datetime.date.fromisoformat(selected_date_raw)
            except ValueError:
                selected_date = timezone.localdate()

        if selected_cohort:
            lessons = Lesson.objects.filter(module__course=selected_cohort.course).order_by('module__order', 'order')
            members = Enrollment.objects.filter(
                enrollment_active_access_q(),
                cohort=selected_cohort,
            ).select_related('student').order_by(
                'student__first_name', 'student__last_name', 'student__username'
            )
            selected_lesson = lessons.filter(id=selected_lesson_id).first() if selected_lesson_id else lessons.first()

        existing_map = {}
        if selected_lesson and members.exists():
            existing_attendance = Attendance.objects.filter(
                enrollment__in=members,
                lesson=selected_lesson,
                date=selected_date,
            )
            existing_map = {row.enrollment_id: row for row in existing_attendance}

        member_rows = []
        for enrollment in members:
            existing = existing_map.get(enrollment.id)
            member_rows.append(
                {
                    'enrollment': enrollment,
                    'status': existing.status if existing else Attendance.STATUS_ABSENT,
                }
            )

        context['lessons'] = lessons
        context['members'] = members
        context['member_rows'] = member_rows
        context['selected_lesson'] = selected_lesson
        context['selected_date'] = selected_date
        context['existing_attendance_map'] = existing_map
        context['status_choices'] = Attendance.STATUS_CHOICES
        return context

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.build_context())
        return context

    def post(self, request, *args, **kwargs):
        context = self.build_context()
        selected_lesson = context.get('selected_lesson')
        selected_date = context.get('selected_date')
        members = context.get('members')

        if not selected_lesson or not members.exists():
            messages.error(request, "Cohort va darsni to'g'ri tanlang.")
            return redirect(request.get_full_path())

        valid_statuses = {choice[0] for choice in Attendance.STATUS_CHOICES}
        updated = 0

        for enrollment in members:
            raw_status = request.POST.get(f"status_{enrollment.id}", "").strip()
            status = raw_status if raw_status in valid_statuses else Attendance.STATUS_ABSENT
            upsert_attendance_and_xp(
                enrollment=enrollment,
                lesson=selected_lesson,
                date=selected_date,
                status=status,
                marked_by=request.user,
            )
            updated += 1

        messages.success(request, f"Davomat saqlandi: {updated} ta o'quvchi.")
        return redirect(request.get_full_path())

class SubscriptionHistoryView(LoginRequiredMixin, RecordsV1Mixin, ListView):
    model = Enrollment
    template_name = 'users/subscriptions.html'
    frontend_v1_template = 'frontend_v1/records/subscriptions.html'
    frontend_v1_title = 'Obunalar'
    context_object_name = 'enrollments'

    def get_queryset(self):
        return (
            self.request.user.enrollments.select_related('cohort', 'cohort__course', 'plan')
            .order_by('-joined_at')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        enrollments = list(context["enrollments"])
        context["active_nav"] = "subscriptions"
        context["active_subscription"] = next(
            (enrollment for enrollment in enrollments if enrollment.has_active_access()),
            enrollments[0] if enrollments else None,
        )
        context["payment_receipts"] = (
            PaymentReceipt.objects.filter(enrollment__student=self.request.user)
            .select_related("enrollment", "enrollment__cohort", "enrollment__cohort__course", "enrollment__plan")
            .order_by("-submitted_at", "-id")
        )
        # Ochiq tarif farqi: owner so'ragan, o'quvchi hali chek yuklamagan.
        context["open_difference"] = (
            PaymentReceipt.objects.filter(
                enrollment__student=self.request.user,
                kind=PaymentReceipt.KIND_DIFFERENCE,
                is_verified=False,
            )
            .select_related("enrollment__cohort__course")
            .order_by("-id")
            .first()
        )
        return context

class CertificateListView(LoginRequiredMixin, RecordsV1Mixin, TemplateView):
    template_name = 'users/certificates.html'
    frontend_v1_template = 'frontend_v1/records/certificates.html'
    frontend_v1_title = 'Sertifikatlar'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['active_nav'] = 'certificates'

        # Gamification badges
        context['earned_badges'] = EarnedBadge.objects.filter(student=user).select_related('badge').order_by('-earned_at', '-id')

        # Course Completion Certificates
        certificates = list(CourseCertificate.objects.filter(student=user).select_related('course').order_by('-issued_at', '-id'))
        # Yangi tekshiruv havolasi (PUB1.5d) — faqat flag yoqilgan va kod bo'lsa; GET hech narsa yozmaydi.
        from courses.certificate_verifier import verify_url

        for certificate in certificates:
            certificate.verify_url = verify_url(certificate)
        context['course_certificates'] = certificates

        return context


from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST
from users import telegram_auth_service as telegram_auth
from users.models import TelegramAuthSession

TELEGRAM_AUTH_UNKNOWN = {'ok': False, 'status': 'not_found', 'message': 'Sessiya topilmadi.'}


@require_POST
def telegram_auth_init(request):
    """Vaqtinchalik token va Telegram deep-linkini yaratadi (POST + CSRF).

    Token shu brauzer sessiyasiga bog'lanadi — keyin faqat shu brauzer uni
    login uchun ishlata oladi. Bitta brauzerda bir vaqtda bitta oqim:
    oldingisi yopiladi (PUB1.0d).
    """
    # Har boshlash bazada sessiya va cookie yozadi: IP bo'yicha cheklanadi (PUB1.0c).
    from users import auth_abuse

    decision = auth_abuse.consume_telegram_init(request)
    if not decision.allowed:
        response = JsonResponse({'ok': False, 'status': 'throttled', 'message': decision.message}, status=429)
        return auth_abuse.apply_throttle_headers(response, decision)
    token = telegram_auth.start_flow(request, request.POST.get('next', ''))
    link = telegram_auth.bot_link(token)
    return JsonResponse({
        'ok': True,
        'token': token,
        'bot_link': link,
        # Kompyuterda: telefon kamerasi bilan skanerlash uchun (PUB1.4e).
        'qr': telegram_auth.qr_data_uri(link),
        # Botdagi tasdiq xabarida ham shu kod ko'rinadi (PUB1.4e).
        'code': telegram_auth.confirmation_code(token),
        # Klient so'rov oralig'i va to'xtash vaqtini serverdan oladi.
        'poll_ms': telegram_auth.POLL_INTERVAL_MS,
        'expires_in': int(TelegramAuthSession.TOKEN_TTL.total_seconds()),
    })


@require_GET
@never_cache
def telegram_auth_status(request, token):
    """Token holatini faqat o'qiydi (polling). Login qilmaydi, hech narsa yozmaydi.

    Muddati o'tgani hisoblanadi, saqlanmaydi. Mavjud emas va boshqa brauzer
    holatlari bir xil javob beradi — token mavjudligini aniqlab bo'lmaydi.
    """
    result = telegram_auth.read_status(request, token)
    if not result.ok:
        return JsonResponse(TELEGRAM_AUTH_UNKNOWN)
    return JsonResponse({'ok': True, 'status': result.status})


@require_POST
def telegram_auth_consume(request, token):
    """Tasdiqlangan tokenni bir marta ishlatib, shu brauzerni login qiladi (POST + CSRF)."""
    result = telegram_auth.consume(request, token)
    if not result.ok:
        return JsonResponse(TELEGRAM_AUTH_UNKNOWN)
    if result.status != TelegramAuthSession.STATUS_AUTHENTICATED:
        return JsonResponse({'ok': True, 'status': result.status})
    return JsonResponse({'ok': True, 'status': result.status, 'redirect_url': result.redirect_url})


@require_POST
def telegram_auth_cancel(request):
    """Shu brauzerdagi oqimni yopadi (POST + CSRF). Boshqa tokenga tegmaydi."""
    telegram_auth.cancel(request)
    return JsonResponse({'ok': True, 'status': 'cancelled'})
