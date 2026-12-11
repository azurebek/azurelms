from django.contrib import admin
from django.utils import timezone

from .models import (
    SystemAuditEvent,
    AIPlanPolicy,
    AISettings,
    AISupplyEvent,
    AISupplyState,
    AIUsageResetEvent,
    AIUserAllowance,
    ReleaseRecord,
)
from core.access import is_control_center_owner

from .service import get_quota_status


class OwnerReadOnlyAIAdmin(admin.ModelAdmin):
    actions = None

    def has_view_permission(self, request, obj=None):
        return is_control_center_owner(request.user)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(AISettings)
class AISettingsAdmin(OwnerReadOnlyAIAdmin):
    list_display = (
        "__str__",
        "enforcement_enabled",
        "supply_enforcement_enabled",
        "supply_daily_request_limit",
        "supply_minute_request_limit",
        "supply_daily_token_limit",
        "guest_demo_enabled",
        "heavy_search_enabled",
        "updated_at",
    )
    readonly_fields = ("updated_at", "updated_by")
    fieldsets = (
        (
            "Foydalanuvchi AI limiti",
            {
                "fields": (
                    "enforcement_enabled",
                    "exempt_staff",
                    "default_5h_token_limit",
                    "default_weekly_token_limit",
                    "default_model",
                    "default_effort",
                )
            },
        ),
        (
            "Global provider supply",
            {
                "fields": (
                    "supply_enforcement_enabled",
                    "supply_daily_request_limit",
                    "supply_minute_request_limit",
                    "supply_daily_token_limit",
                    "supply_default_reservation_tokens",
                    "supply_cooldown_seconds",
                    "guest_demo_enabled",
                    "heavy_search_enabled",
                )
            },
        ),
        ("Audit", {"fields": ("updated_by", "updated_at")}),
    )


@admin.register(AISupplyEvent)
class AISupplyEventAdmin(admin.ModelAdmin):
    list_display = (
        "reserved_at",
        "call_type",
        "provider",
        "model_name",
        "status",
        "actual_requests",
        "accounted_tokens",
        "error_kind",
    )
    list_filter = ("bucket_date", "call_type", "provider", "status", "error_kind")
    search_fields = ("request_key", "model_name", "user__username", "user__email")
    date_hierarchy = "reserved_at"
    fields = (
        "request_key",
        "bucket_date",
        "call_type",
        "provider",
        "model_name",
        "user",
        "status",
        "reserved_requests",
        "reserved_tokens",
        "actual_requests",
        "prompt_tokens",
        "completion_tokens",
        "total_tokens",
        "accounted_requests",
        "accounted_tokens",
        "error_kind",
        "reserved_at",
        "completed_at",
        "updated_at",
    )
    readonly_fields = fields

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(AISupplyState)
class AISupplyStateAdmin(admin.ModelAdmin):
    list_display = ("__str__", "circuit_status", "circuit_open_until", "opened_at", "updated_at")
    fields = ("singleton", "circuit_status", "circuit_open_until", "opened_at", "updated_at")
    readonly_fields = fields

    @admin.display(description="Circuit")
    def circuit_status(self, obj):
        return (
            "OPEN / COOLDOWN"
            if obj.circuit_open_until and obj.circuit_open_until > timezone.now()
            else "CLOSED"
        )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(AIPlanPolicy)
class AIPlanPolicyAdmin(OwnerReadOnlyAIAdmin):
    list_display = ("plan", "token_limit_5h", "token_limit_weekly", "is_active", "updated_at")
    list_filter = ("is_active",)


@admin.register(AIUserAllowance)
class AIUserAllowanceAdmin(OwnerReadOnlyAIAdmin):
    list_display = ("user", "usage_summary", "is_blocked", "override_5h_token_limit", "override_weekly_token_limit", "updated_at")
    list_filter = ("is_blocked",)
    search_fields = ("user__username", "user__email", "user__first_name", "user__last_name")
    readonly_fields = ("usage_summary", "updated_at")

    @admin.display(description="Joriy usage (5h / hafta)")
    def usage_summary(self, obj):
        status = get_quota_status(obj.user, read_only=True)
        if status.reason in {"exempt", "disabled"}:
            return f"({status.reason})"
        return f"{status.used_5h:,}/{status.limit_5h:,}  ·  {status.used_weekly:,}/{status.limit_weekly:,}"


@admin.register(AIUsageResetEvent)
class AIUsageResetEventAdmin(OwnerReadOnlyAIAdmin):
    list_display = ("created_at", "kind", "scope", "window", "reason", "affected_count", "created_by")
    list_filter = ("kind", "scope", "window")
    readonly_fields = ("affected_count", "created_by", "created_at")


@admin.register(SystemAuditEvent)
class SystemAuditEventAdmin(admin.ModelAdmin):
    """Append-only ledger — admin faqat o'qiydi.

    Model darajasida ham himoyalangan (`save`/`delete` bloklaydi); bu yerdagi
    ruxsatlar faqat oxirgi to'siq va UI'da adashtirmaslik uchun.
    """

    list_display = ("created_at", "action", "outcome", "actor_label", "target_label", "source")
    list_filter = ("action", "outcome", "source", "created_at")
    search_fields = ("action", "actor_label", "target_label", "reason", "request_id")
    date_hierarchy = "created_at"
    readonly_fields = tuple(
        field.name for field in SystemAuditEvent._meta.fields
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ReleaseRecord)
class ReleaseRecordAdmin(admin.ModelAdmin):
    """Release yozuvi buyruqlar bilan boshqariladi, admin faqat ko'radi.

    Qaror `manage.py release_decision` orqali qabul qilinadi — u audit
    ledgeriga ham yozadi. Admin'dan tahrirlash o'sha izni chetlab o'tardi.
    """

    list_display = ("commit_sha", "decision", "migrations_applied", "pending_count", "last_seen_at")
    list_filter = ("decision",)
    search_fields = ("commit_sha", "note")
    readonly_fields = tuple(field.name for field in ReleaseRecord._meta.fields)

    @admin.display(description="Qo'llanmagan")
    def pending_count(self, obj):
        return len(obj.unapplied_migrations)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
