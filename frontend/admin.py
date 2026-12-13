import json

from django.contrib import admin
from django.http import JsonResponse
from django.urls import path
from django.utils.html import format_html

from .models import (
    LandingAIFeature,
    LandingExamSkill,
    LandingHeroSlide,
    LandingHeroSlideMetric,
    LandingLevelStage,
    LandingPage,
    LandingPortalListItem,
    LandingPortalTab,
    LandingProcessStep,
    Statistic,
    Testimonial,
    AboutPage,
    AboutStatistic,
    TeamMember,
    LandingNavItem,
    AuthPageSettings,
    SiteSettings,
    LegalPage,
)

@admin.register(LandingPage)
class LandingPageAdmin(admin.ModelAdmin):
    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    fieldsets = (
        (
            "Yon panel (rail)",
            {
                "fields": (
                    "rail_tagline",
                    ("rail_footer_line_one", "rail_footer_line_two"),
                )
            },
        ),
        (
            "Hero matnlari",
            {
                "fields": (
                    ("hero_kicker_left", "hero_kicker_right"),
                    "hero_badge",
                    ("hero_title_start", "hero_title_highlight", "hero_title_end"),
                    "hero_subtitle",
                    ("hero_primary_label", "hero_secondary_label"),
                )
            },
        ),
        (
            "Demo dashboard (mock brauzer)",
            {
                "description": "Hero ostidagi ko'rgazma dashboard kartasi.",
                "fields": (
                    "demo_url",
                    ("demo_course_kicker", "demo_course_name", "demo_progress"),
                    ("demo_next_title", "demo_next_time", "demo_next_badge"),
                    ("demo_stat_one_value", "demo_stat_one_label"),
                    ("demo_stat_two_value", "demo_stat_two_label"),
                    ("demo_stat_three_value", "demo_stat_three_label"),
                ),
            },
        ),
        (
            "Hero foni",
            {
                "description": "Bu bo'lim bo'sh qolsa bosh sahifada default nozik gradient fon ishlatiladi.",
                "fields": ("hero_background_image", "hero_background_video", "hero_background_transparency"),
            },
        ),
        (
            "Hero media kartasi",
            {
                "fields": ("hero_image", "hero_video"),
            },
        ),
        (
            "\"Qanday ishlaydi?\" bo'limi",
            {
                "fields": (
                    ("how_it_works_title", "how_it_works_subtitle"),
                    ("how_it_works_background_image", "how_it_works_background_video"),
                    ("how_it_works_step_one_title", "how_it_works_step_one_description"),
                    ("how_it_works_step_two_title", "how_it_works_step_two_description"),
                    ("how_it_works_step_three_title", "how_it_works_step_three_description"),
                    ("how_it_works_step_four_title", "how_it_works_step_four_description"),
                ),
            },
        ),
        (
            "Footer foni",
            {
                "fields": (
                    "footer_background_preset",
                    "footer_background_image",
                    "footer_background_video",
                ),
            },
        ),
        (
            "Bottom CTA",
            {
                "fields": (
                    "cta_kicker",
                    "cta_title",
                    "cta_description",
                    ("cta_primary_label", "cta_secondary_label"),
                    "cta_background_preset",
                    "cta_background_image",
                    "cta_background_video",
                ),
            },
        ),
        (
            "Daraja yo'li bo'limi",
            {
                "description": "Bosqichlar ro'yxati alohida \"Daraja yo'li bosqichlari\"da tahrirlanadi.",
                "fields": (
                    "path_kicker",
                    "path_title",
                    "path_subtitle",
                ),
            },
        ),
        (
            "AI repetitor bo'limi",
            {
                "description": "Xususiyatlar ro'yxati alohida \"AI repetitor xususiyatlari\"da tahrirlanadi.",
                "fields": (
                    "ai_kicker",
                    "ai_title",
                    "ai_subtitle",
                    "ai_demo_session_label",
                    "ai_demo_question",
                    "ai_demo_answer",
                    "ai_demo_input_placeholder",
                ),
            },
        ),
        (
            "Imtihon muhiti bo'limi",
            {
                "description": "Ko'nikma kartalari alohida \"Imtihon ko'nikmalari\"da tahrirlanadi.",
                "fields": (
                    "exam_kicker",
                    "exam_title",
                    "exam_subtitle",
                ),
            },
        ),
        (
            "Sertifikat bo'limi",
            {
                "fields": (
                    "cert_kicker",
                    "cert_title",
                    "cert_text",
                    "cert_cta_label",
                    ("cert_sample_number", "cert_sample_label"),
                    ("cert_sample_course", "cert_sample_name", "cert_sample_score"),
                    ("cert_sample_date", "cert_sample_location"),
                ),
            },
        ),
        (
            "Pastki CTA va footer",
            {
                "fields": (
                    "final_cta_title",
                    "final_cta_secondary_label",
                    "footer_tagline",
                    (
                        "footer_col_platform_title",
                        "footer_col_company_title",
                        "footer_col_legal_title",
                        "footer_col_contact_title",
                    ),
                    "footer_copyright",
                ),
            },
        ),
        (
            "Pastki public bloklar",
            {
                "fields": (
                    ("portal_media_label", "portal_program_title"),
                    ("portal_cover_label", "portal_cover_title"),
                    "search_placeholder",
                    ("courses_section_kicker", "courses_section_title", "courses_section_link_label"),
                    ("process_section_kicker", "testimonials_section_kicker", "testimonials_section_title"),
                ),
            },
        ),
    )

    def has_add_permission(self, request):
        # Yagona (Singleton) model uchun faqat 1 ta yozuv yaratishga ruxsat beramiz.
        return False


class LandingHeroSlideMetricInline(admin.TabularInline):
    model = LandingHeroSlideMetric
    extra = 3
    fields = ("value", "label", "order")


@admin.register(LandingHeroSlide)
class LandingHeroSlideAdmin(admin.ModelAdmin):
    list_display = ("title", "gradient_preset", "layout", "is_active", "order")
    list_editable = ("gradient_preset", "layout", "is_active", "order")
    list_filter = ("is_active", "gradient_preset", "layout")
    inlines = (LandingHeroSlideMetricInline,)
    fieldsets = (
        (
            "Slide sozlamalari",
            {
                "fields": (
                    ("is_active", "order"),
                    ("layout", "gradient_preset", "chart_preset"),
                )
            },
        ),
        (
            "Asosiy matn",
            {
                "fields": (
                    "kicker",
                    "title",
                    "subtitle",
                    ("primary_label", "primary_url"),
                    ("secondary_label", "secondary_url"),
                )
            },
        ),
        (
            "Asosiy karta",
            {
                "fields": (
                    ("poster_kicker", "poster_year_label"),
                    ("poster_title", "poster_text"),
                    ("poster_chip_one", "poster_chip_two", "poster_chip_three"),
                )
            },
        ),
        (
            "Yon karta",
            {
                "fields": (
                    ("side_label", "side_title"),
                    "side_text",
                )
            },
        ),
    )


@admin.register(LandingPortalTab)
class LandingPortalTabAdmin(admin.ModelAdmin):
    list_display = ("label", "url", "is_active", "is_visible", "order")
    list_editable = ("is_active", "is_visible", "order")


@admin.register(LandingPortalListItem)
class LandingPortalListItemAdmin(admin.ModelAdmin):
    list_display = ("text", "is_visible", "order")
    list_editable = ("is_visible", "order")


@admin.register(LandingProcessStep)
class LandingProcessStepAdmin(admin.ModelAdmin):
    list_display = ("title", "icon_class", "is_visible", "order")
    def has_change_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(AboutPage)
class AboutPageAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        # Yagona (Singleton) model
        return not AboutPage.objects.exists()

@admin.register(LandingLevelStage)
class LandingLevelStageAdmin(admin.ModelAdmin):
    list_display = ("title", "level_range", "lessons_count", "duration", "status", "is_visible", "order")
    list_editable = ("status", "is_visible", "order")
    list_filter = ("status", "is_visible")
    fields = (
        ("is_visible", "order"),
        ("title", "level_range"),
        "description",
        ("lessons_count", "duration"),
        ("status", "status_label"),
    )


@admin.register(LandingAIFeature)
class LandingAIFeatureAdmin(admin.ModelAdmin):
    list_display = ("text", "is_visible", "order")
    list_editable = ("is_visible", "order")


@admin.register(LandingExamSkill)
class LandingExamSkillAdmin(admin.ModelAdmin):
    list_display = ("name", "meta", "icon_class", "is_visible", "order")
    list_editable = ("meta", "icon_class", "is_visible", "order")


@admin.register(Statistic)
class StatisticAdmin(admin.ModelAdmin):
    list_display = ('label', 'display_value', 'numeric_value', 'suffix', 'is_active', 'order')
    list_editable = ('is_active', 'order')
    fields = ("label", "numeric_value", ("suffix", "decimals"), "value", "is_active", "order")

@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'rating', 'is_active')
    list_filter = ('is_active', 'rating')
    # Rozilik faqat owner sahifasi (backoffice/claims/) orqali — sabab, tasdiq va
    # audit bilan (PUB1.2a). Matn tahrirlansa rozilik o'zi eskiradi.
    readonly_fields = (
        'display_name', 'consent_scope', 'consent_confirmed_at', 'consent_revoked_at',
        'source_reference', 'consent_digest',
    )

@admin.register(AboutStatistic)
class AboutStatisticAdmin(admin.ModelAdmin):
    list_display = ('label', 'value', 'order')
    list_editable = ('order',)

@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'role_1', 'order')
    list_editable = ('order',)


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    readonly_fields = ("contact_phone", "contact_email", "payment_card_number",
                       "payment_card_holder", "payment_provider_label", "payment_instruction")
    fieldsets = (
        (
            "Brend va logo",
            {
                "fields": (
                    ("brand_name", "brand_tagline"),
                    "logo_mark_text",
                    ("logo_image", "logo_dark_image"),
                    ("logo_mark_image", "favicon_image"),
                )
            },
        ),
        (
            "Asosiy kontaktlar",
            {
                "fields": (
                    "company_description",
                    ("contact_phone", "contact_email"),
                    "contact_address",
                    "support_url",
                )
            },
        ),
        (
            "Checkout to'lov rekvizitlari",
            {
                "fields": (
                    "payment_card_number",
                    "payment_card_holder",
                    "payment_provider_label",
                    "payment_instruction",
                )
            },
        ),
        (
            "Ijtimoiy tarmoqlar",
            {
                "fields": (
                    "telegram_url",
                    "instagram_url",
                    "youtube_url",
                    "facebook_url",
                )
            },
        ),
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        if form.changed_data:
            obj.save(update_fields=form.changed_data)


@admin.register(LandingNavItem)
class LandingNavItemAdmin(admin.ModelAdmin):
    list_display = ("drag_handle", "label", "placement", "kind_label", "custom_url", "is_visible", "order")
    list_display_links = ("label",)
    list_editable = ("placement", "is_visible", "order")
    list_filter = ("placement", "key", "is_visible")
    ordering = ("placement", "order", "id")
    fields = ("placement", "label", "key", "custom_url", "open_in_new_tab", "is_visible", "order")

    class Media:
        css = {"all": ("admin/css/landing_nav_sort.css",)}
        js = ("admin/js/landing_nav_sort.js",)

    @admin.display(description="")
    def drag_handle(self, obj):
        return format_html(
            '<span class="nav-drag-handle" data-object-id="{}" title="Tartibni sudrab o\'zgartiring">⋮⋮</span>',
            obj.pk,
        )

    @admin.display(description="Link turi", ordering="key")
    def kind_label(self, obj):
        return obj.get_key_display()

    def get_urls(self):
        custom_urls = [
            path("reorder/", self.admin_site.admin_view(self.reorder_view), name="frontend_landingnavitem_reorder"),
        ]
        return custom_urls + super().get_urls()

    def reorder_view(self, request):
        if request.method != "POST":
            return JsonResponse({"error": "Method not allowed."}, status=405)

        try:
            payload = json.loads(request.body.decode("utf-8"))
            ordered_ids = [int(item_id) for item_id in payload.get("ordered_ids", [])]
        except (TypeError, ValueError, json.JSONDecodeError):
            return JsonResponse({"error": "Invalid payload."}, status=400)

        existing_ids = set(self.model.objects.filter(id__in=ordered_ids).values_list("id", flat=True))
        if len(existing_ids) != len(set(ordered_ids)):
            return JsonResponse({"error": "IDs mismatch."}, status=400)

        for index, item_id in enumerate(ordered_ids, start=1):
            self.model.objects.filter(pk=item_id).update(order=index)

        return JsonResponse({"ok": True})


@admin.register(AuthPageSettings)
class AuthPageSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        (
            "Umumiy matnlar",
            {
                "fields": (
                    "meta_description",
                    "topbar_back_label",
                    ("help_prompt", "help_link_label"),
                )
            },
        ),
        (
            "Login sahifasi",
            {
                "fields": (
                    "login_visual_kicker",
                    "login_visual_title",
                    "login_visual_description",
                    "login_panel_badge",
                    "login_panel_heading",
                    "login_panel_intro",
                    ("login_footer_prompt", "login_footer_link_label"),
                )
            },
        ),
        (
            "Register sahifasi",
            {
                "fields": (
                    "register_visual_kicker",
                    "register_visual_title",
                    "register_visual_description",
                    "register_panel_badge",
                    "register_panel_heading",
                    "register_panel_intro",
                    ("register_footer_prompt", "register_footer_link_label"),
                )
            },
        ),
    )

    def has_add_permission(self, request):
        return not AuthPageSettings.objects.exists()


@admin.register(LegalPage)
class LegalPageAdmin(admin.ModelAdmin):
    list_display = ("page_type", "title", "updated_at")
    readonly_fields = ("updated_at",)
