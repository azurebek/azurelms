"""Canonical idempotency and recovery records. No bodies or attachment names."""
import uuid

from django.conf import settings
from django.db import models
from django.db.models.signals import pre_delete
from django.dispatch import receiver
from django.utils import timezone


class MessengerActorSubject(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    opaque_ref = models.UUIDField(unique=True, default=uuid.uuid4, editable=False)
    state = models.CharField(max_length=16, default="live")
    created_at = models.DateTimeField(auto_now_add=True)
    unlinked_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(state="live", user__isnull=False, unlinked_at=None)
                | models.Q(state="pseudonymized", user=None, unlinked_at__isnull=False),
                name="chat_actor_consistency",
            ),
        ]


class ChatOperationReceipt(models.Model):
    operation_id = models.UUIDField()
    actor_kind = models.CharField(max_length=20)
    actor_subject = models.ForeignKey(MessengerActorSubject, null=True, on_delete=models.PROTECT)
    service_scope = models.CharField(max_length=96, null=True)
    room = models.ForeignKey("ChatRoom", on_delete=models.PROTECT)
    command_type = models.CharField(max_length=40)
    client_message_id = models.CharField(max_length=80, null=True)
    payload_hash = models.CharField(max_length=64)
    hash_version = models.CharField(max_length=40)
    key_id = models.CharField(max_length=24)
    result_kind = models.CharField(max_length=32)
    result_id = models.UUIDField(null=True)
    result_version = models.PositiveIntegerField(null=True)
    message_sequence = models.PositiveBigIntegerField(null=True)
    event_cursor = models.PositiveBigIntegerField(null=True)
    status = models.CharField(max_length=24, default="accepted")
    error_code = models.CharField(max_length=48, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True)
    compacted_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(actor_kind="user", actor_subject__isnull=False, service_scope=None)
                | (models.Q(actor_kind__in=["system", "ai_worker", "telegram_service"],
                            actor_subject=None, service_scope__isnull=False) & ~models.Q(service_scope="")),
                name="chat_receipt_actor",
            ),
            models.UniqueConstraint(fields=["actor_subject", "operation_id"],
                                    condition=models.Q(actor_kind="user"), name="chat_actor_operation"),
            models.UniqueConstraint(fields=["actor_kind", "service_scope", "operation_id"],
                                    condition=models.Q(actor_subject=None), name="chat_service_operation"),
        ]


class MessengerEventTransportRoute(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True, default=1)
    mode = models.CharField(max_length=24, default="compatibility")
    generation = models.PositiveBigIntegerField(default=1)
    admission_paused = models.BooleanField(default=False)
    changed_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(pk=1, mode__in=["compatibility", "v2"]),
                                   name="chat_singleton_route"),
        ]


class PublishWork(models.Model):
    status = models.CharField(max_length=24, default="pending")
    attempt = models.PositiveIntegerField(default=0)
    available_at = models.DateTimeField(default=timezone.now)
    lease_token = models.UUIDField(null=True)
    lease_expires_at = models.DateTimeField(null=True)
    safe_error = models.CharField(max_length=40, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    published_at = models.DateTimeField(null=True)

    class Meta:
        abstract = True
        indexes = [
            models.Index(fields=["status", "available_at"]),
            models.Index(fields=["status", "lease_expires_at"]),
        ]


class ChatEventOutbox(PublishWork):
    event_id = models.UUIDField(unique=True)
    room = models.ForeignKey("ChatRoom", on_delete=models.PROTECT, related_name="events")
    event_cursor = models.PositiveBigIntegerField()
    message_sequence = models.PositiveBigIntegerField(null=True)
    message = models.ForeignKey("Message", on_delete=models.PROTECT, null=True, related_name="events")
    version = models.PositiveIntegerField()
    event_type = models.CharField(max_length=48)
    transport_generation = models.PositiveBigIntegerField()
    last_recipient = models.PositiveBigIntegerField(default=0)

    class Meta(PublishWork.Meta):
        constraints = [
            models.UniqueConstraint(fields=["room", "event_cursor"], name="chat_room_event_cursor"),
        ]


class MessengerUserStream(models.Model):
    recipient = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, primary_key=True)
    next_user_event_cursor = models.PositiveBigIntegerField(default=1)
    retention_floor = models.PositiveBigIntegerField(default=0)


class MessengerUserEvent(models.Model):
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    user_event_cursor = models.PositiveBigIntegerField()
    logical_key = models.CharField(max_length=156, unique=True)
    event_type = models.CharField(max_length=48)
    room = models.ForeignKey("ChatRoom", on_delete=models.PROTECT)
    room_event = models.ForeignKey(ChatEventOutbox, null=True, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["recipient", "user_event_cursor"], name="chat_user_event_cursor"),
        ]


class ChatEventDelivery(PublishWork):
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    user_event = models.OneToOneField(MessengerUserEvent, on_delete=models.CASCADE)
    delivery_key = models.CharField(max_length=156, unique=True)
    transport_generation = models.PositiveBigIntegerField()


# Keep a stable receipt identity after account removal, without a user link.
@receiver(pre_delete, sender=settings.AUTH_USER_MODEL)
def unlink_subject(sender, instance, using, **kwargs):
    MessengerActorSubject.objects.using(using).filter(user_id=instance.pk).update(
        user=None, state="pseudonymized", unlinked_at=timezone.now(),
    )
