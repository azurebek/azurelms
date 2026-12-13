import uuid

from django.db import models
from django.conf import settings
from django.utils import timezone
from cohorts.models import Cohort
from core.private_storage import private_media_storage
from courses.models import Course, Lesson
from django.contrib.auth import get_user_model

from .event_models import (
    ChatEventDelivery, ChatEventOutbox, ChatOperationReceipt, MessengerActorSubject,
    MessengerEventTransportRoute, MessengerUserEvent, MessengerUserStream,
)
from .membership_models import (
    ChatMembership, ChatMembershipTenure, MessengerRuntimeInstanceLease, MessengerCutoverReceipt,
)

User = get_user_model()


class ChatRoom(models.Model):

    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, null=True)
    # Null kind identifies unclassified legacy rooms until audited backfill.
    kind = models.CharField(max_length=24, null=True, editable=False)
    status = models.CharField(max_length=12, default="active", editable=False)
    course = models.ForeignKey(Course, null=True, editable=False, on_delete=models.PROTECT)
    learner = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, editable=False,
                                on_delete=models.PROTECT, related_name="learner_chats")
    history_ready = models.BooleanField(default=False, editable=False)
    source_key = models.CharField(max_length=64, null=True, editable=False)
    next_sequence = models.PositiveBigIntegerField(default=1, editable=False)
    next_event_cursor = models.PositiveBigIntegerField(default=1, editable=False)
    event_retention_floor = models.PositiveBigIntegerField(default=0, editable=False)
    access_version = models.PositiveBigIntegerField(default=1, editable=False)
    last_message = models.ForeignKey("Message", null=True, on_delete=models.SET_NULL,
                                     editable=False, related_name="+")
    last_activity_at = models.DateTimeField(null=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True, null=True)

    # Chat xonasi turlari
    ROOM_TYPES = (
        ('group', 'Guruh Chati (Cohort)'),
        ('private', 'Shaxsiy (1:1)'),
        ('ai', 'Azure AI Yordamchisi'),
    )

    room_type = models.CharField(max_length=10, choices=ROOM_TYPES, verbose_name="Chat turi")
    name = models.CharField(max_length=200, blank=True, null=True, help_text="Guruh nomi yoki AI bot nomi")

    # Agar chat guruhga tegishli bo'lsa
    cohort = models.ForeignKey(Cohort, on_delete=models.CASCADE, null=True, blank=True, related_name='group_chats')

    # Chatda kimlar ishtirok etyapti? (1:1 uchun 2 ta odam, AI uchun 1 ta odam)
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='chat_rooms')

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_room_type_display()} | {self.name or 'Chat'}"

    class Meta:
        verbose_name = "Chat Xonasi"
        verbose_name_plural = "Chat Xonalari"
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(kind__isnull=True)
                    | models.Q(kind="academic_group", room_type="group", cohort__isnull=False,
                               course__isnull=False, learner__isnull=True)
                    | models.Q(kind="academic_direct", room_type="private", learner__isnull=False,
                               course__isnull=False, cohort__isnull=True)
                    | models.Q(kind="ai_private", room_type="ai", learner__isnull=False,
                               cohort__isnull=True, course__isnull=True)
                    | models.Q(kind="support", room_type="private", cohort__isnull=True)
                ), name="chat_valid_subject",
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=["active", "read_only", "closed", "archived"])
                | models.Q(status="draft", kind__isnull=False, kind="ai_private"),
                name="chat_valid_status",
            ),
            models.UniqueConstraint(fields=["cohort"], condition=models.Q(
                kind="academic_group", status="active"), name="chat_one_active_group"),
            models.UniqueConstraint(fields=["learner", "course"], condition=models.Q(
                kind="academic_direct", status="active"), name="chat_one_active_direct"),
            models.UniqueConstraint(fields=["learner", "source_key"], condition=models.Q(
                kind="ai_private", status="active", source_key__isnull=False), name="chat_single_source"),
            models.UniqueConstraint(fields=["learner"], condition=models.Q(
                kind="ai_private", status="draft"), name="chat_one_empty_draft"),
        ]


class Message(models.Model):
    public_id = models.UUIDField(default=uuid.uuid4, null=True, editable=False, unique=True)
    sequence = models.PositiveBigIntegerField(null=True, editable=False)
    client_message_id = models.CharField(max_length=80, null=True, editable=False)
    client_payload_hash = models.CharField(max_length=64, blank=True, editable=False)
    hash_version = models.CharField(max_length=40, blank=True, editable=False)
    key_id = models.CharField(max_length=24, blank=True, editable=False)
    idempotency_origin = models.CharField(max_length=24, blank=True, editable=False)
    kind = models.CharField(max_length=16, blank=True, editable=False)
    version = models.PositiveIntegerField(default=1, editable=False)
    operation_receipt = models.OneToOneField(ChatOperationReceipt, on_delete=models.PROTECT,
                                              null=True, editable=False, related_name="message")
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='messages')

    # Xabarni kim yozdi? (Agar AI yozgan bo'lsa, sender bo'sh qolishi mumkin)
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    text = models.TextField(verbose_name="Xabar matni")
    # Private: chat biriktirmasi faqat xona ishtirokchilariga ochiladi (A0b).
    attachment = models.FileField(
        upload_to="messenger/attachments/%Y/%m/%d",
        null=True,
        blank=True,
        storage=private_media_storage,
    )
    attachment_name = models.CharField(max_length=255, blank=True, default="")
    attachment_content_type = models.CharField(max_length=120, blank=True, default="")
    attachment_size = models.PositiveIntegerField(default=0)

    is_ai_response = models.BooleanField(default=False, help_text="Bu xabarni AI yozganmi?")
    is_deleted = models.BooleanField(default=False)

    # SEHRLI MAYDON: O'quvchi qaysi darsda turib savol bergani shu yerda saqlanadi
    context_lesson = models.ForeignKey(Lesson, on_delete=models.SET_NULL, null=True, blank=True,
                                       help_text="Kontekst uchun dars")

    created_at = models.DateTimeField(auto_now_add=True)
    edited_at = models.DateTimeField(null=True, blank=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    is_read = models.BooleanField(default=False, verbose_name="O'qildimi?")

    @property
    def display_text(self):
        if self.is_deleted:
            return "Xabar o'chirilgan"
        if self.text:
            return self.text
        if self.attachment_name:
            return self.attachment_name
        return ""

    @property
    def attachment_url(self):
        """Ruxsat tekshiradigan havola — private storage public URL bermaydi."""
        if not self.attachment or self.is_deleted or not self.pk:
            return ""
        from django.urls import reverse

        return reverse("messenger:message_attachment", args=[self.pk])

    @property
    def is_image_attachment(self):
        return (self.attachment_content_type or "").startswith("image/")

    @property
    def attachment_size_label(self):
        size = int(self.attachment_size or 0)
        if size >= 1024 * 1024:
            return f"{size / (1024 * 1024):.1f} MB"
        if size >= 1024:
            return f"{size / 1024:.0f} KB"
        return f"{size} B" if size else ""

    def __str__(self):
        sender_name = self.sender.username if self.sender else "Azure AI"
        return f"{sender_name}: {self.text[:30]}..."

    class Meta:
        ordering = ['created_at']  # Xabarlar doim vaqti bo'yicha ketma-ket chiqadi
        verbose_name = "Xabar"
        verbose_name_plural = "Xabarlar"
        constraints = [
            models.UniqueConstraint(fields=["room", "sequence"], condition=models.Q(sequence__isnull=False),
                                    name="chat_message_order"),
            models.UniqueConstraint(fields=["room", "sender", "client_message_id"],
                                    condition=models.Q(client_message_id__isnull=False), name="chat_message_nonce"),
            models.CheckConstraint(
                condition=models.Q(sequence__isnull=True)
                | (models.Q(sequence__gt=0, public_id__isnull=False, client_message_id__isnull=False)
                   & (models.Q(idempotency_origin="legacy_backfilled", operation_receipt=None,
                               client_message_id__startswith="legacy:")
                      | models.Q(idempotency_origin="client_supplied", operation_receipt__isnull=False))),
                name="chat_message_receipt",
            ),
        ]
        indexes = [
            models.Index(fields=['created_at']),
            models.Index(fields=['room', 'created_at']),
            models.Index(fields=['room', 'is_deleted', 'created_at']),
        ]


class ChatRoomUserState(models.Model):
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name="user_states")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="chat_room_states")
    is_pinned = models.BooleanField(default=False)
    last_read_at = models.DateTimeField(null=True, blank=True)
    last_read_sequence = models.PositiveBigIntegerField(default=0, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def mark_read(self, when=None):
        self.last_read_at = when or timezone.now()
        self.save(update_fields=["last_read_at", "updated_at"])

    def __str__(self):
        return f"{self.user} | {self.room_id} | pinned={self.is_pinned}"

    class Meta:
        verbose_name = "Chat room user state"
        verbose_name_plural = "Chat room user states"
        constraints = [
            models.UniqueConstraint(fields=["room", "user"], name="unique_chat_room_user_state"),
        ]
        indexes = [
            models.Index(fields=["user", "is_pinned", "updated_at"]),
            models.Index(fields=["room", "user"]),
        ]


class AILongTermMemory(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='ai_memory')
    learned_facts = models.TextField(blank=True, default="")
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"AI Memory for {self.user.username}"


class AIMemoryFact(models.Model):
    CATEGORY_PREFERENCE = "preference"
    CATEGORY_LEARNING_GOAL = "learning_goal"
    CATEGORY_WEAK_TOPIC = "weak_topic"
    CATEGORY_SCHEDULE = "schedule"
    CATEGORY_PROFILE = "profile"
    CATEGORY_DO_NOT_REMEMBER = "do_not_remember"
    CATEGORY_OTHER = "other"
    CATEGORY_CHOICES = (
        (CATEGORY_PREFERENCE, "Preference"),
        (CATEGORY_LEARNING_GOAL, "Learning goal"),
        (CATEGORY_WEAK_TOPIC, "Weak topic"),
        (CATEGORY_SCHEDULE, "Schedule"),
        (CATEGORY_PROFILE, "Profile"),
        (CATEGORY_DO_NOT_REMEMBER, "Do not remember"),
        (CATEGORY_OTHER, "Other"),
    )

    STATUS_ACTIVE = "active"
    STATUS_ARCHIVED = "archived"
    STATUS_REJECTED = "rejected"
    STATUS_CHOICES = (
        (STATUS_ACTIVE, "Active"),
        (STATUS_ARCHIVED, "Archived"),
        (STATUS_REJECTED, "Rejected"),
    )

    VISIBILITY_USER_VISIBLE = "user_visible"
    VISIBILITY_INTERNAL = "internal"
    VISIBILITY_CHOICES = (
        (VISIBILITY_USER_VISIBLE, "User visible"),
        (VISIBILITY_INTERNAL, "Internal"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="ai_memory_facts")
    category = models.CharField(max_length=32, choices=CATEGORY_CHOICES, default=CATEGORY_OTHER)
    key = models.CharField(max_length=120, blank=True, default="")
    value = models.TextField()
    source_message = models.ForeignKey(
        Message,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="generated_memory_facts",
    )
    source_room = models.ForeignKey(
        ChatRoom,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="generated_memory_facts",
    )
    confidence = models.FloatField(default=0.8)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
    visibility = models.CharField(max_length=20, choices=VISIBILITY_CHOICES, default=VISIBILITY_USER_VISIBLE)
    fingerprint = models.CharField(max_length=64)
    metadata = models.JSONField(blank=True, default=dict)
    embedding = models.JSONField(default=list, blank=True)
    embedding_model = models.CharField(max_length=80, blank=True, default="")
    embedding_dim = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_used_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} | {self.category}: {self.value[:60]}"

    class Meta:
        verbose_name = "AI Memory Fact"
        verbose_name_plural = "AI Memory Facts"
        constraints = [
            models.UniqueConstraint(fields=["user", "fingerprint"], name="unique_ai_memory_fact_fingerprint"),
        ]
        indexes = [
            models.Index(fields=["user", "status", "category"]),
            models.Index(fields=["user", "updated_at"]),
            models.Index(fields=["user", "embedding_model"]),
            models.Index(fields=["fingerprint"]),
        ]


class AIMemoryTrace(models.Model):
    EVENT_RETRIEVED = "retrieved"
    EVENT_SAVED = "saved"
    EVENT_SKIPPED = "skipped"
    EVENT_ARCHIVED = "archived"
    EVENT_CHOICES = (
        (EVENT_RETRIEVED, "Retrieved"),
        (EVENT_SAVED, "Saved"),
        (EVENT_SKIPPED, "Skipped"),
        (EVENT_ARCHIVED, "Archived"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="ai_memory_traces")
    fact = models.ForeignKey(
        AIMemoryFact,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="trace_events",
    )
    room = models.ForeignKey(
        ChatRoom,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ai_memory_traces",
    )
    event_type = models.CharField(max_length=24, choices=EVENT_CHOICES)
    reason = models.TextField(blank=True, default="")
    score = models.FloatField(null=True, blank=True)
    metadata = models.JSONField(blank=True, default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} | {self.event_type} | {self.reason[:50]}"

    class Meta:
        verbose_name = "AI Memory Trace"
        verbose_name_plural = "AI Memory Traces"
        indexes = [
            models.Index(fields=["user", "event_type", "created_at"]),
            models.Index(fields=["fact", "created_at"]),
        ]


class AIConversationSummary(models.Model):
    room = models.OneToOneField(ChatRoom, on_delete=models.CASCADE, related_name="ai_conversation_summary")
    summary_text = models.TextField(blank=True, default="")
    covered_message = models.ForeignKey(
        Message,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="covered_by_ai_summaries",
    )
    covered_message_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"AI summary for room {self.room_id}"

    class Meta:
        verbose_name = "AI Conversation Summary"
        verbose_name_plural = "AI Conversation Summaries"
        indexes = [
            models.Index(fields=["updated_at"]),
        ]


class AIResponseRun(models.Model):
    STATUS_PENDING = "pending"
    STATUS_RUNNING = "running"
    STATUS_SUCCEEDED = "succeeded"
    STATUS_FALLBACK = "fallback"
    STATUS_FAILED = "failed"
    STATUS_CHOICES = (
        (STATUS_PENDING, "Pending"),
        (STATUS_RUNNING, "Running"),
        (STATUS_SUCCEEDED, "Succeeded"),
        (STATUS_FALLBACK, "Fallback"),
        (STATUS_FAILED, "Failed"),
    )

    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name="ai_response_runs")
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="ai_response_runs")
    user_message = models.ForeignKey(
        Message,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ai_response_runs",
    )
    ai_message = models.ForeignKey(
        Message,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ai_generated_runs",
    )
    context_lesson = models.ForeignKey(Lesson, on_delete=models.SET_NULL, null=True, blank=True)
    client_message_id = models.CharField(max_length=80, blank=True, default="")
    idempotency_key = models.CharField(max_length=180, blank=True, default="")
    user_question = models.TextField(blank=True, default="")
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_PENDING)
    model_name = models.CharField(max_length=120, blank=True, default="")
    skill_slug = models.CharField(max_length=80, blank=True, default="")
    # Token hisobi (AI limit-boshqaruvi shu maydonlar yig'indisiga tayanadi)
    prompt_tokens = models.PositiveIntegerField(default=0)
    completion_tokens = models.PositiveIntegerField(default=0)
    total_tokens = models.PositiveIntegerField(default=0)
    error_message = models.TextField(blank=True, default="")
    duration_ms = models.PositiveIntegerField(default=0)
    metadata = models.JSONField(blank=True, default=dict)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"AI run {self.id} | {self.room_id} | {self.status}"

    class Meta:
        verbose_name = "AI Response Run"
        verbose_name_plural = "AI Response Runs"
        indexes = [
            models.Index(fields=["room", "created_at"]),
            models.Index(fields=["student", "status", "created_at"]),
            models.Index(fields=["user_message", "status"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["idempotency_key"],
                condition=~models.Q(idempotency_key=""),
                name="unique_ai_run_idempotency_key",
            ),
        ]


class LessonRAGChunk(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="rag_chunks")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="rag_chunks")
    chunk_index = models.PositiveIntegerField(default=0)
    chunk_text = models.TextField()
    chunk_hash = models.CharField(max_length=64)
    content_hash = models.CharField(max_length=64)
    token_count = models.PositiveIntegerField(default=0)
    embedding = models.JSONField(default=list, blank=True)
    embedding_model = models.CharField(max_length=80, default="gemini-embedding-001")
    embedding_dim = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "RAG Chunk"
        verbose_name_plural = "RAG Chunklar"
        unique_together = ("lesson", "chunk_index", "embedding_model")
        indexes = [
            models.Index(fields=["course", "lesson"]),
            models.Index(fields=["lesson", "embedding_model"]),
            models.Index(fields=["updated_at"]),
        ]

    def __str__(self):
        return f"Chunk {self.chunk_index} | {self.lesson.title}"

class AIFeedback(models.Model):
    # AI javoblari uchun feedback (Thumbs up/down)
    RATING_POSITIVE = 1
    RATING_NEGATIVE = -1
    RATING_CHOICES = (
        (RATING_POSITIVE, 'Ijobiy (Thumbs Up)'),
        (RATING_NEGATIVE, 'Salbiy (Thumbs Down)'),
    )

    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='feedback_entries')
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='ai_feedback_entries',
    )
    rating = models.SmallIntegerField(choices=RATING_CHOICES)
    comment = models.TextField(blank=True, default="", help_text="Qo'shimcha izoh")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.student} -> message {self.message_id} | {self.rating}"

    @property
    def is_positive(self):
        return self.rating == self.RATING_POSITIVE

    class Meta:
        verbose_name = "AI Feedback"
        verbose_name_plural = "AI Feedbacklar"
        unique_together = ("message", "student")
        indexes = [
            models.Index(fields=["rating", "created_at"]),
            models.Index(fields=["student", "created_at"]),
        ]


class SmartFormSession(models.Model):
    STATUS_CREATED = 'created'
    STATUS_COLLECTING = 'collecting'
    STATUS_VALIDATING = 'validating'
    STATUS_READY = 'ready'
    STATUS_SUBMITTING = 'submitting'
    STATUS_COMPLETED = 'completed'
    STATUS_FAILED = 'failed'
    STATUS_EXPIRED = 'expired'
    STATUS_CANCELLED = 'cancelled'

    STATUS_CHOICES = (
        (STATUS_CREATED, 'Created'),
        (STATUS_COLLECTING, 'Collecting'),
        (STATUS_VALIDATING, 'Validating'),
        (STATUS_READY, 'Ready'),
        (STATUS_SUBMITTING, 'Submitting'),
        (STATUS_COMPLETED, 'Completed'),
        (STATUS_FAILED, 'Failed'),
        (STATUS_EXPIRED, 'Expired'),
        (STATUS_CANCELLED, 'Cancelled'),
    )

    # Faol (suhbat davom etayotgan) statuslar — tugallanganlari bundan tashqarida.
    # DIQQAT: qiymatlar lowercase; avvalgi kod UPPERCASE bilan exclude qilib,
    # tugagan sessionlarni ham "faol" deb hisoblardi (xona abadiy forma rejimida qolardi).
    ACTIVE_STATUSES = (
        STATUS_CREATED,
        STATUS_COLLECTING,
        STATUS_VALIDATING,
        STATUS_READY,
        STATUS_SUBMITTING,
    )

    chat_room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='smart_form_sessions')
    schema_name = models.CharField(max_length=120, help_text="Registry name of the form (e.g. 'user_onboarding')")
    state = models.JSONField(default=dict, blank=True, help_text="Unified state (fields, values, status)")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_CREATED)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @classmethod
    def active_for_room(cls, room):
        """Xonadagi faol smart-form sessiyasi (bo'lmasa None)."""
        if not room:
            return None
        return (
            cls.objects.filter(chat_room=room, status__in=cls.ACTIVE_STATUSES)
            .order_by("-created_at")
            .first()
        )

    def __str__(self):
        return f"{self.schema_name} | {self.chat_room} | {self.status}"

    class Meta:
        verbose_name = "Smart Form Session"
        verbose_name_plural = "Smart Form Sessions"
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["chat_room", "status"]),
        ]
