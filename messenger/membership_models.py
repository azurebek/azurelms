"""Room membership, access intervals and replica compatibility."""
from django.conf import settings
from django.db import models
from django.utils import timezone


class ChatMembership(models.Model):
    room = models.ForeignKey("ChatRoom", on_delete=models.PROTECT, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="chat_memberships")
    role = models.CharField(max_length=16)
    state = models.CharField(max_length=16, default="active")
    source_kind = models.CharField(max_length=24)
    source_id = models.PositiveBigIntegerField(null=True)
    current_tenure = models.OneToOneField("ChatMembershipTenure", null=True, on_delete=models.PROTECT,
                                          related_name="+")
    is_pinned = models.BooleanField(default=False)
    archived_at = models.DateTimeField(null=True)
    muted_until = models.DateTimeField(null=True)
    notification_level = models.CharField(max_length=16, default="non_group")
    web_notification_enabled = models.BooleanField(default=True)
    telegram_notification_enabled = models.BooleanField(default=False)
    quiet_timezone = models.CharField(max_length=64, null=True)
    quiet_start_local = models.TimeField(null=True)
    quiet_end_local = models.TimeField(null=True)
    state_version = models.PositiveBigIntegerField(default=1)
    preference_version = models.PositiveBigIntegerField(default=1)
    policy_version = models.PositiveIntegerField(default=1)
    created_by_operation_id = models.UUIDField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["room", "user"], name="chat_membership_pair"),
            models.CheckConstraint(condition=models.Q(role__in=["learner", "instructor", "owner", "support"]),
                                   name="chat_membership_role"),
            models.CheckConstraint(condition=models.Q(state__in=["active", "left", "revoked", "suspended"]),
                                   name="chat_membership_state"),
            models.CheckConstraint(condition=models.Q(notification_level__in=["all", "non_group", "none"]),
                                   name="chat_notification_level"),
            models.CheckConstraint(
                condition=models.Q(quiet_timezone__isnull=True, quiet_start_local__isnull=True,
                                   quiet_end_local__isnull=True)
                | models.Q(quiet_timezone__isnull=False, quiet_start_local__isnull=False, quiet_end_local__isnull=False),
                name="chat_quiet_complete",
            ),
        ]
        indexes = [models.Index(fields=["user", "state", "room"])]


class ChatMembershipTenure(models.Model):
    membership = models.ForeignKey(ChatMembership, on_delete=models.PROTECT, related_name="tenures")
    room_snapshot = models.PositiveBigIntegerField()
    user_snapshot = models.PositiveBigIntegerField()
    source_kind = models.CharField(max_length=24)
    source_id = models.PositiveBigIntegerField(null=True)
    visible_from_sequence = models.PositiveBigIntegerField(null=True)
    visible_until_sequence = models.PositiveBigIntegerField(null=True)
    visible_from_event_cursor = models.PositiveBigIntegerField(null=True)
    visible_until_event_cursor = models.PositiveBigIntegerField(null=True)
    last_read_sequence = models.PositiveBigIntegerField(default=0)
    joined_at = models.DateTimeField(default=timezone.now)
    left_at = models.DateTimeField(null=True)
    join_reason = models.CharField(max_length=40)
    close_reason = models.CharField(max_length=40, blank=True)
    join_operation_id = models.UUIDField(null=True)
    join_receipt = models.ForeignKey("ChatOperationReceipt", on_delete=models.PROTECT, null=True, related_name="+")
    close_receipt = models.ForeignKey("ChatOperationReceipt", on_delete=models.PROTECT, null=True, related_name="+")
    close_operation_id = models.UUIDField(null=True)
    boundary_state = models.CharField(max_length=16, default="provisional")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["membership"], condition=models.Q(left_at=None),
                                    name="chat_one_open_tenure"),
            models.CheckConstraint(
                condition=models.Q(boundary_state="provisional")
                | (models.Q(visible_from_sequence__isnull=False)
                   & (models.Q(left_at=None) | models.Q(visible_until_sequence__isnull=False))
                   & (models.Q(boundary_state="sequence_final")
                      | (models.Q(boundary_state="final", visible_from_event_cursor__isnull=False)
                         & (models.Q(left_at=None) | models.Q(visible_until_event_cursor__isnull=False))))),
                name="chat_tenure_bounds",
            ),
            models.CheckConstraint(
                condition=models.Q(left_at__isnull=False, left_at__gte=models.F("joined_at"))
                | models.Q(left_at=None, visible_until_sequence=None, visible_until_event_cursor=None),
                name="chat_tenure_lifetime",
            ),
        ]


class MessengerCutoverReceipt(models.Model):
    """Append-only evidence of a coordinated generation change."""
    generation = models.PositiveBigIntegerField(unique=True)
    mode = models.CharField(max_length=24)
    release_sha = models.CharField(max_length=64)
    manifest_hash = models.CharField(max_length=64)
    min_membership_epoch = models.PositiveIntegerField()
    min_writer_epoch = models.PositiveIntegerField()
    min_schema_epoch = models.PositiveIntegerField()
    min_event_epoch = models.PositiveIntegerField()
    rooms = models.PositiveBigIntegerField()
    messages = models.PositiveBigIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValueError("Append a new transport generation")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Preserve Messenger cutover evidence")


class MessengerRuntimeInstanceLease(models.Model):
    release_sha = models.CharField(max_length=64)
    manifest_hash = models.CharField(max_length=64)
    role = models.CharField(max_length=32)
    instance_id = models.UUIDField()
    supported_membership_epoch = models.PositiveIntegerField()
    supported_writer_epoch = models.PositiveIntegerField()
    supported_schema_epoch = models.PositiveIntegerField()
    supported_event_epoch = models.PositiveIntegerField()
    lease_expires_at = models.DateTimeField(db_index=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["role", "instance_id"], name="chat_runtime_replica")]
