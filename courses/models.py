import datetime
import re
import uuid
from io import BytesIO
from pathlib import Path

from django.db import models, router, transaction
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.validators import MaxValueValidator, MinValueValidator
from django_ckeditor_5.fields import CKEditor5Field
from django.db.models import Sum
from django.utils.functional import cached_property
from django.utils import timezone

from core.private_storage import private_media_storage
from PIL import Image, ImageOps

from .catalog import SEARCH_SOURCE_FIELDS, refresh_search_text, search_document
from .cover_art import GRADIENT_PRESET_CHOICES, build_cover_data_uri


READING_TASK_OPTION_TYPES = {"single_choice", "multiple_choice"}
READING_TASK_SHARED_OPTION_TYPES = {
    "true_false_not_given",
    "yes_no_not_given",
    "matching",
}
READING_TASK_TEXT_TYPES = {"text_input", "structured_gap_fill", "diagram_label"}


def normalize_reading_value(value, *, case_sensitive=False, punctuation_sensitive=False):
    text = (value or "").strip()
    if not punctuation_sensitive:
        text = re.sub(r"[^\w\s-]", " ", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()
    if not case_sensitive:
        text = text.casefold()
    return text


class CourseQuerySet(models.QuerySet):
    """Ommaviy yozuvlar ham qidiruv proyeksiyasini eskirtirmaydi (PUB1.3a)."""

    def bulk_create(self, objs, *args, **kwargs):
        objs = list(objs)
        for obj in objs:
            obj.search_text = search_document(obj.title, obj.description)
        return super().bulk_create(objs, *args, **kwargs)

    def update(self, **kwargs):
        if "search_text" in kwargs or not SEARCH_SOURCE_FIELDS & kwargs.keys():
            return super().update(**kwargs)
        pks = list(self.values_list("pk", flat=True))
        count = super().update(**kwargs)
        refresh_search_text(self.model.objects.filter(pk__in=pks))
        return count

    update.alters_data = True


class Course(models.Model):
    # Kursning asosiy ma'lumotlari
    from django.conf import settings
    
    LEVEL_CHOICES = (
        ('beginner', 'Boshlang\'ich (A1-A2)'),
        ('intermediate', 'O\'rta (B1-B2)'),
        ('advanced', 'Mukammal (C1-C2)'),
    )
    title = models.CharField(max_length=200, verbose_name="Kurs nomi")
    description = CKEditor5Field(verbose_name="Kurs tavsifi", config_name='default')
    instructor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='courses', verbose_name="O'qituvchi")
    
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='beginner', verbose_name="Daraja")
    duration = models.PositiveIntegerField(default=20, help_text="Kursning taxminiy davomiyligi (soatlarda)")
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Kurs narxi (UZS)")
    thumbnail = models.ImageField(upload_to='courses/thumbnails/', blank=True, null=True, verbose_name="Kurs rasmi")
    cover_mode = models.CharField(
        max_length=20,
        choices=(
            ("image", "Yuklangan rasm"),
            ("gradient", "Gradient cover"),
        ),
        default="image",
        verbose_name="Cover turi",
        help_text="Agar rasm yuklamasangiz, tanlangan gradient preset avtomatik ishlaydi.",
    )
    gradient_preset = models.CharField(
        max_length=40,
        choices=GRADIENT_PRESET_CHOICES,
        default="aurora_blush",
        verbose_name="Gradient preset",
    )
    gradient_cover_title = models.CharField(
        max_length=80,
        blank=True,
        verbose_name="Gradient markaziy yozuvi",
        help_text="Bo'sh qoldirilsa kurs nomi ishlatiladi.",
    )
    gradient_cover_label = models.CharField(
        max_length=48,
        blank=True,
        verbose_name="Gradient kichik badge matni",
        help_text="Bo'sh qoldirilsa kurs darajasi ishlatiladi.",
    )
    preview_video = models.FileField(upload_to='courses/previews/', blank=True, null=True, verbose_name="Tanishtiruv videosi")
    certificate_requires_all_assignments_approved = models.BooleanField(
        default=False,
        verbose_name="Sertifikat uchun barcha assignmentlar tasdiqlansin",
    )
    certificate_min_lesson_completion_percent = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name="Sertifikat uchun minimal lesson completion (%)",
    )
    certificate_min_attendance_percent = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name="Sertifikat uchun minimal attendance (%)",
    )
    
    is_active = models.BooleanField(default=True, verbose_name="Faolmi?")
    created_at = models.DateTimeField(auto_now_add=True)
    # Katalog qidiruvi uchun nom + tavsifning oddiy, normallashgan matni
    # (`courses/catalog.py`). Boy HTML'da qidirilmaydi; qo'lda tahrirlanmaydi.
    search_text = models.TextField(blank=True, default="", editable=False)
    STANDARD_COVER_SIZE = (1200, 1100)

    objects = CourseQuerySet.as_manager()

    @property
    def lessons_count(self):
        if hasattr(self, 'annotated_lessons_count'):
            return self.annotated_lessons_count
        return Lesson.objects.filter(module__course=self).count()

    @property
    def students_count(self):
        if hasattr(self, 'annotated_students_count'):
            return self.annotated_students_count
        from cohorts.models import Enrollment
        return Enrollment.objects.with_active_access().filter(cohort__course=self).values('student').distinct().count()

    @property
    def instructor_display_name(self):
        if not self.instructor:
            return "AzureLMS Instructor"
        full_name = self.instructor.get_full_name().strip()
        return full_name or self.instructor.username

    @property
    def instructor_initial(self):
        return self.instructor_display_name[:1].upper()

    @property
    def cover_display_title(self):
        return (self.gradient_cover_title or "").strip() or self.title

    @property
    def cover_display_label(self):
        return (self.gradient_cover_label or "").strip() or self.get_level_display()

    @property
    def uses_gradient_cover(self):
        return self.cover_mode == "gradient" or not bool(self.thumbnail)

    @property
    def uses_uploaded_image_cover(self):
        return bool(self.thumbnail) and self.cover_mode == "image"

    @property
    def show_cover_text_overlay(self):
        return self.uses_uploaded_image_cover

    @cached_property
    def cover_media_url(self):
        if self.thumbnail and self.cover_mode == "image":
            return self.thumbnail.url
        return build_cover_data_uri(
            title=self.cover_display_title,
            preset_key=self.gradient_preset,
        )

    def _thumbnail_needs_normalization(self):
        if not self.thumbnail or self.cover_mode != "image":
            return False

        if not getattr(self.thumbnail, "_committed", True):
            return True

        if not self.pk:
            return True

        current = type(self).objects.filter(pk=self.pk).values("thumbnail", "cover_mode").first()
        if not current:
            return True

        return current["cover_mode"] != "image"

    def _build_normalized_thumbnail(self):
        if not self.thumbnail:
            return None

        self.thumbnail.open("rb")
        try:
            with Image.open(self.thumbnail) as image:
                image = ImageOps.exif_transpose(image)
                if image.mode not in ("RGB", "RGBA"):
                    image = image.convert("RGBA")

                if image.mode == "RGBA":
                    background = Image.new("RGB", image.size, "#ffffff")
                    background.paste(image, mask=image.getchannel("A"))
                    image = background
                else:
                    image = image.convert("RGB")

                image = ImageOps.fit(
                    image,
                    self.STANDARD_COVER_SIZE,
                    method=Image.Resampling.LANCZOS,
                    centering=(0.5, 0.5),
                )

                buffer = BytesIO()
                image.save(buffer, format="JPEG", quality=90, optimize=True)
                buffer.seek(0)

                stem = Path(self.thumbnail.name).stem[:40] or "course-cover"
                filename = f"{stem}-{uuid.uuid4().hex[:8]}.jpg"
                return ContentFile(buffer.getvalue(), name=filename)
        finally:
            self.thumbnail.close()

    def save(self, *args, **kwargs):
        if self._thumbnail_needs_normalization():
            normalized_thumbnail = self._build_normalized_thumbnail()
            if normalized_thumbnail is not None:
                self.thumbnail = normalized_thumbnail

        self.__dict__.pop("cover_media_url", None)
        self.search_text = search_document(self.title, self.description)
        update_fields = kwargs.get("update_fields")
        if update_fields is not None and SEARCH_SOURCE_FIELDS & set(update_fields):
            kwargs["update_fields"] = {*update_fields, "search_text"}
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Kurs"
        verbose_name_plural = "Kurslar"


class Module(models.Model):
    # Kurs ichidagi bo'limlar (Masalan: "1-Oy: Asoslar")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200, verbose_name="Modul nomi")
    order = models.PositiveIntegerField(default=0, verbose_name="Tartib raqami")

    def __str__(self):
        return f"{self.course.title} | {self.title}"

    class Meta:
        ordering = ['order']
        verbose_name = "Modul"
        verbose_name_plural = "Modullar"


class Lesson(models.Model):
    # Asosiy dars ma'lumotlari
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=200, verbose_name="Dars mavzusi")
    video_url = models.URLField(blank=True, null=True, help_text="YouTube Unlisted havolasi")

    # AI RAG va chiroyli dizayn uchun maydon!
    content = CKEditor5Field(blank=True, null=True, config_name='default',
                             help_text="Dars qoidalari, matnlari va tushuntirishlar")

    order = models.PositiveIntegerField(default=0, verbose_name="Dars tartibi")
    xp_reward = models.PositiveIntegerField(default=10, help_text="Darsga kirgani uchun beriladigan XP")

    @property
    def embed_video_url(self):
        if not self.video_url:
            return None
        # Extract video ID from youtube.com/watch?v=ID or youtu.be/ID
        match = re.search(r'(?:v=|youtu\.be/|youtube\.com/embed/)([^&?]+)', self.video_url)
        if match:
            video_id = match.group(1)
            # Use youtube-nocookie.com to prevent "Error 153 Video player configuration error" 
            return f"https://www.youtube-nocookie.com/embed/{video_id}?rel=0"
        return self.video_url

    def __str__(self):
        return f"{self.module.title} -> {self.title}"

    class Meta:
        ordering = ['order']
        verbose_name = "Dars"
        verbose_name_plural = "Darslar"


class Assignment(models.Model):
    # Darsga biriktirilgan vazifalar
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='assignments')
    title = models.CharField(max_length=200, verbose_name="Vazifa nomi")
    description = CKEditor5Field(verbose_name="Vazifa sharti", config_name='default')
    max_xp = models.PositiveIntegerField(default=50, verbose_name="Maksimal XP")

    def __str__(self):
        return f"Vazifa: {self.title}"

    class Meta:
        verbose_name = "Vazifa"
        verbose_name_plural = "Vazifalar"


class AssignmentSubmission(models.Model):
    STATUS_PENDING = "pending"
    STATUS_APPROVED = "approved"
    STATUS_NEEDS_REVISION = "needs_revision"
    STATUS_CHOICES = (
        (STATUS_PENDING, "Tekshiruv kutilmoqda"),
        (STATUS_APPROVED, "Tasdiqlangan"),
        (STATUS_NEEDS_REVISION, "Qayta ishlash kerak"),
    )

    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name="submissions")
    student = models.ForeignKey(
        "users.CustomUser",
        on_delete=models.CASCADE,
        related_name="assignment_submissions",
        verbose_name="O'quvchi",
    )
    answer_text = models.TextField(blank=True, verbose_name="Javob matni")
    # Private: o'quvchining ishi. Faqat egasi, kurs o'qituvchisi va owner
    # `courses:submission_file` orqali ocha oladi (A0b).
    attachment = models.FileField(
        upload_to="assignments/submissions/%Y/%m/",
        blank=True,
        null=True,
        verbose_name="Biriktirma",
        storage=private_media_storage,
    )
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_PENDING)
    teacher_feedback = models.TextField(blank=True, verbose_name="O'qituvchi izohi")
    awarded_xp = models.PositiveIntegerField(default=0, verbose_name="Berilgan XP")
    reviewed_by = models.ForeignKey(
        "users.CustomUser",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_assignment_submissions",
        verbose_name="Tekshirgan o'qituvchi",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name="Tekshirilgan vaqt")
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # Review forms must detect writes even when the wall clock does not advance.
    review_revision = models.PositiveBigIntegerField(default=0, editable=False)

    class Meta:
        unique_together = ("assignment", "student")
        ordering = ["-updated_at"]
        verbose_name = "Vazifa topshirig'i"
        verbose_name_plural = "Vazifa topshiriqlari"

    def __str__(self):
        return f"{self.student.username} -> {self.assignment.title}"

    def save(self, *args, **kwargs):
        update_fields = kwargs.get('update_fields')
        if update_fields is not None and not update_fields:
            return super().save(*args, **kwargs)
        using = kwargs.get('using') or router.db_for_write(type(self), instance=self)
        kwargs['using'] = using
        with transaction.atomic(using=using):
            current = (type(self)._base_manager.using(using).select_for_update()
                       .filter(pk=self.pk).values_list('review_revision', flat=True).first()) if self.pk is not None else None
            self.review_revision = current + 1 if current is not None else 0
            if update_fields is not None:
                kwargs['update_fields'] = set(update_fields) | {'review_revision'}
            return super().save(*args, **kwargs)

    @property
    def review_revision_token(self):
        # Versioned format also rejects old timestamp-based forms after deploy.
        return f'submission:{self.pk}:{self.review_revision}'

    @property
    def is_approved(self):
        return self.status == self.STATUS_APPROVED


class CohortLessonRelease(models.Model):
    cohort = models.ForeignKey("cohorts.Cohort", on_delete=models.CASCADE, related_name="lesson_releases")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="cohort_releases")
    is_released = models.BooleanField(default=True, verbose_name="Ochilganmi")
    released_by = models.ForeignKey(
        "users.CustomUser",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="released_lessons",
        verbose_name="Ochgan admin/o'qituvchi",
    )
    released_at = models.DateTimeField(default=timezone.now, verbose_name="Ochilgan vaqt")
    release_note = models.CharField(max_length=255, blank=True, verbose_name="Izoh")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("cohort", "lesson")
        ordering = ["lesson__module__order", "lesson__order"]
        verbose_name = "Guruh dars accessi"
        verbose_name_plural = "Guruh dars accesslari"

    def __str__(self):
        state = "open" if self.is_released else "locked"
        return f"{self.cohort.name} -> {self.lesson.title} ({state})"


class LessonProgress(models.Model):
    enrollment = models.ForeignKey(
        "cohorts.Enrollment",
        on_delete=models.CASCADE,
        related_name="lesson_progress",
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="progress_records",
    )
    is_completed = models.BooleanField(default=False, verbose_name="Yakunlanganmi")
    started_at = models.DateTimeField(auto_now_add=True)
    last_accessed_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("enrollment", "lesson")
        ordering = ["-last_accessed_at"]
        verbose_name = "Dars progressi"
        verbose_name_plural = "Dars progresslari"
        indexes = [
            models.Index(fields=['enrollment', 'is_completed']),
            models.Index(fields=['last_accessed_at']),
        ]

    def __str__(self):
        return f"{self.enrollment.student.username} -> {self.lesson.title}"


# --- IMTIHON (EXAM) TIZIMI ---

class ExamQuerySet(models.QuerySet):
    def published(self):
        return self.filter(publication_status=self.model.Publication.PUBLISHED)


class Exam(models.Model):
    class Publication(models.TextChoices):
        DRAFT = "draft", "Qoralama"
        PUBLISHED = "published", "Nashr etilgan"

    EXAM_TYPES = (
        ('visa', 'Visa (Orali\'q Imtihon)'),
        ('final', 'Final (Yakuniy Imtihon)'),
    )

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='exams')
    publication_status = models.CharField(
        max_length=12, choices=Publication.choices, default=Publication.DRAFT, editable=False,
    )
    published_at = models.DateTimeField(null=True, blank=True, editable=False)
    authoring_revision = models.PositiveBigIntegerField(default=0, editable=False)
    objects = ExamQuerySet.as_manager()
    title = models.CharField(max_length=200, verbose_name="Imtihon nomi (Masalan: A1 Final)")
    exam_type = models.CharField(max_length=10, choices=EXAM_TYPES, verbose_name="Imtihon turi")
    weight_percentage = models.PositiveIntegerField(help_text="Umumiy bahodagi o'rni (Masalan: Visa=40, Final=60)")
    passing_score = models.PositiveIntegerField(default=60, help_text="O'tish uchun kerakli minimal foiz")
    max_attempts = models.PositiveIntegerField(
        default=2,
        help_text="O'quvchi ushbu imtihonni maksimal necha marta topshira oladi.",
    )
    prerequisite_exam = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="unlocked_exams",
        verbose_name="Talab qilinadigan oldingi imtihon",
    )
    requires_all_assignments_approved = models.BooleanField(
        default=False,
        verbose_name="Imtihon uchun barcha assignmentlar tasdiqlansin",
    )
    minimum_lesson_completion_percent = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name="Imtihon uchun minimal lesson completion (%)",
    )
    minimum_attendance_percent = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name="Imtihon uchun minimal attendance (%)",
    )

    def __str__(self):
        return f"{self.course.title} - {self.get_exam_type_display()}"

    @property
    def is_published(self):
        return self.publication_status == self.Publication.PUBLISHED

    def clean(self):
        super().clean()
        if not self.prerequisite_exam_id:
            return
        if self.prerequisite_exam_id == self.id:
            raise ValidationError(
                {"prerequisite_exam": "Imtihon o'zini o'zi prerequisite qila olmaydi."}
            )
        if self.course_id and self.prerequisite_exam.course_id != self.course_id:
            raise ValidationError(
                {"prerequisite_exam": "Prerequisite imtihon shu kurs ichida bo'lishi kerak."}
            )

    @property
    def total_time_limit_minutes(self):
        section_limits = self.sections.values_list("time_limit_minutes", flat=True)
        return sum(section_limits)

    class Meta:
        verbose_name = "Imtihon"
        verbose_name_plural = "Imtihonlar"


def exam_listening_audio_path(section, filename):
    return f"exam-listening/{section.exam_id}/{uuid.uuid4().hex}{Path(filename).suffix.lower()}"


class ExamSection(models.Model):
    STRUCTURED_SECTION_TYPES = ("reading", "listening")
    SECTION_TYPES = (
        ('reading', 'O\'qish (Reading)'),
        ('listening', 'Eshitish (Listening)'),
        ('writing', 'Yozish (Writing)'),
        ('speaking', 'Gapirish (Speaking)'),
        ('grammar_quiz', 'Grammatika va Lug\'at (Test)'),
    )

    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='sections')
    title = models.CharField(max_length=200, verbose_name="Bo'lim nomi")
    section_type = models.CharField(max_length=20, choices=SECTION_TYPES)

    # Boyitilgan matnlar
    instructions = CKEditor5Field(verbose_name="O'quvchiga shartni tushuntirish", config_name='default')
    reading_text = CKEditor5Field(blank=True, null=True, config_name='default', verbose_name="Reading uchun matn")

    media_url = models.URLField(blank=True, null=True, help_text="Listening uchun YouTube/Audio link")
    listening_audio = models.FileField(
        upload_to=exam_listening_audio_path, storage=private_media_storage, blank=True,
        editable=False, verbose_name="Imtihon audiosi",
    )
    audio_play_limit = models.PositiveIntegerField(
        default=0,
        verbose_name="Audio tinglash limiti",
        help_text="Listening audiosi necha marta eshitilishi mumkin. 0 = cheksiz.",
    )
    max_score = models.PositiveIntegerField(help_text="Ushbu bo'lim uchun beriladigan maksimal ball")
    time_limit_minutes = models.PositiveIntegerField(default=30, help_text="Ushbu bo'limni ishlash uchun beriladigan vaqt (daqiqa)")
    order = models.PositiveIntegerField(default=0, verbose_name="Tartib raqami")

    def __str__(self):
        return f"{self.exam.title} | {self.get_section_type_display()}"

    class Meta:
        ordering = ['order']
        verbose_name = "Imtihon Bo'limi"
        verbose_name_plural = "Imtihon Bo'limlari"


class ExamSectionAttemptState(models.Model):
    attempt = models.ForeignKey(
        "ExamAttempt",
        on_delete=models.CASCADE,
        related_name="section_states",
        verbose_name="Imtihon urinishi",
    )
    section = models.ForeignKey(
        ExamSection,
        on_delete=models.CASCADE,
        related_name="attempt_states",
        verbose_name="Bo'lim",
    )
    state = models.JSONField(default=dict, blank=True, verbose_name="Runtime state")
    started_at = models.DateTimeField(auto_now_add=True, verbose_name="Boshlangan vaqt")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Yangilangan vaqt")

    class Meta:
        unique_together = ("attempt", "section")
        ordering = ["section__order", "id"]
        verbose_name = "Imtihon bo'limi runtime state"
        verbose_name_plural = "Imtihon bo'limi runtime statelari"

    def clean(self):
        super().clean()
        if self.attempt_id and self.section_id and self.attempt.exam_id != self.section.exam_id:
            raise ValidationError(
                {"section": "Bo'lim ushbu urinishdagi imtihonga tegishli emas."}
            )

    def __str__(self):
        return f"{self.attempt} | {self.section.title}"


class ReadingPassage(models.Model):
    section = models.ForeignKey(
        ExamSection,
        on_delete=models.CASCADE,
        related_name="reading_passages",
        verbose_name="Reading bo'limi",
    )
    title = models.CharField(max_length=200, blank=True, verbose_name="Passage sarlavhasi")
    body = CKEditor5Field(
        blank=True,
        null=True,
        config_name="default",
        verbose_name="Passage matni",
    )
    paragraph_labels = models.JSONField(
        default=list,
        blank=True,
        verbose_name="Paragraf label ro'yxati",
        help_text="Masalan: ['A', 'B', 'C']",
    )
    order = models.PositiveIntegerField(default=0, verbose_name="Tartib")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Reading passage"
        verbose_name_plural = "Reading passagelar"

    def clean(self):
        super().clean()
        if self.section_id and self.section.section_type not in ExamSection.STRUCTURED_SECTION_TYPES:
            raise ValidationError(
                {"section": "Matn faqat o‘qish yoki eshitish bo‘limiga tegishli bo‘lishi mumkin."}
            )
        if self.paragraph_labels and not isinstance(self.paragraph_labels, list):
            raise ValidationError(
                {"paragraph_labels": "Paragraf label ro'yxati list ko'rinishida bo'lishi kerak."}
            )

    def __str__(self):
        return self.title or f"{self.section.title} passage #{self.order + 1}"


def exam_diagram_image_path(task, filename):
    return f"exam-diagrams/{task.section.exam_id}/{uuid.uuid4().hex}{Path(filename).suffix.lower()}"


class ReadingTask(models.Model):
    TASK_TYPES = (
        ("single_choice", "Multiple choice (single)"),
        ("multiple_choice", "Multiple choice (multi-select)"),
        ("true_false_not_given", "True / False / Not Given"),
        ("yes_no_not_given", "Yes / No / Not Given"),
        ("matching", "Matching"),
        ("text_input", "Sentence completion / short answer"),
        ("structured_gap_fill", "Summary / Note / Table / Flow-chart"),
        ("diagram_label", "Diagram label completion"),
    )
    DISPLAY_VARIANTS = (
        ("", "Default"),
        ("matching_information", "Matching information"),
        ("matching_headings", "Matching headings"),
        ("matching_features", "Matching features"),
        ("matching_sentence_endings", "Matching sentence endings"),
        ("sentence_completion", "Sentence completion"),
        ("short_answer", "Short-answer"),
        ("summary_completion", "Summary completion"),
        ("note_completion", "Note completion"),
        ("table_completion", "Table completion"),
        ("flowchart_completion", "Flow-chart completion"),
        ("diagram_labels", "Diagram labels"),
    )

    section = models.ForeignKey(
        ExamSection,
        on_delete=models.CASCADE,
        related_name="reading_tasks",
        verbose_name="Reading bo'limi",
    )
    passage = models.ForeignKey(
        ReadingPassage,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tasks",
        verbose_name="Passage",
    )
    title = models.CharField(max_length=200, blank=True, verbose_name="Task sarlavhasi")
    task_type = models.CharField(max_length=32, choices=TASK_TYPES, verbose_name="Task engine turi")
    display_variant = models.CharField(
        max_length=40,
        choices=DISPLAY_VARIANTS,
        blank=True,
        verbose_name="UI ko'rinishi",
    )
    instructions = CKEditor5Field(
        blank=True,
        null=True,
        config_name="default",
        verbose_name="Task ko'rsatmasi",
    )
    body = CKEditor5Field(
        blank=True,
        null=True,
        config_name="default",
        verbose_name="Task body / layout",
        help_text="Summary, table yoki diagram uchun asosiy HTML/tuzilma shu yerda saqlanadi.",
    )
    diagram_image = models.FileField(
        upload_to=exam_diagram_image_path, storage=private_media_storage, blank=True,
        editable=False, verbose_name="Imtihon diagrammasi",
    )
    diagram_alt = models.CharField(max_length=255, blank=True, verbose_name="Diagramma tavsifi")
    order = models.PositiveIntegerField(default=0, verbose_name="Tartib")
    question_from = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Boshlanish raqami",
    )
    question_to = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Tugash raqami",
    )
    max_selections_per_item = models.PositiveIntegerField(
        default=1,
        verbose_name="Item uchun maksimal tanlov",
    )
    max_words_per_answer = models.PositiveIntegerField(
        default=0,
        verbose_name="Javobdagi maksimal so'z soni",
        help_text="0 bo'lsa cheklov yo'q.",
    )
    allow_option_reuse = models.BooleanField(
        default=True,
        verbose_name="Variantlarni qayta ishlatish mumkinmi",
    )
    allow_review_flag = models.BooleanField(
        default=True,
        verbose_name="Review flag ruxsat etilsin",
    )
    case_sensitive_grading = models.BooleanField(
        default=False,
        verbose_name="Text gradingda katta-kichik harf farqi hisobga olinsin",
    )
    punctuation_sensitive = models.BooleanField(
        default=False,
        verbose_name="Text gradingda tinish belgilari hisobga olinsin",
    )
    metadata = models.JSONField(default=dict, blank=True, verbose_name="Qo'shimcha task metadata")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Reading task"
        verbose_name_plural = "Reading tasklar"

    @property
    def uses_shared_options(self):
        return self.task_type in READING_TASK_SHARED_OPTION_TYPES

    @property
    def expects_item_options(self):
        return self.task_type in READING_TASK_OPTION_TYPES

    @property
    def expects_text_answers(self):
        return self.task_type in READING_TASK_TEXT_TYPES

    def clean(self):
        super().clean()
        if self.section_id and self.section.section_type not in ExamSection.STRUCTURED_SECTION_TYPES:
            raise ValidationError(
                {"section": "Topshiriq faqat o‘qish yoki eshitish bo‘limiga tegishli bo‘lishi mumkin."}
            )
        if self.passage_id and self.passage.section_id != self.section_id:
            raise ValidationError(
                {"passage": "Passage shu reading section ichida bo'lishi kerak."}
            )
        if self.question_from and self.question_to and self.question_from > self.question_to:
            raise ValidationError(
                {"question_to": "Tugash raqami boshlanish raqamidan kichik bo'lishi mumkin emas."}
            )
        if self.task_type == "multiple_choice" and self.max_selections_per_item < 2:
            raise ValidationError(
                {"max_selections_per_item": "Multi-select task uchun kamida 2 tanlov ruxsat etilishi kerak."}
            )
        if self.task_type != "multiple_choice" and self.max_selections_per_item < 1:
            raise ValidationError(
                {"max_selections_per_item": "Kamida 1 ta tanlov ruxsat etilishi kerak."}
            )
        if self.expects_text_answers and self.max_words_per_answer < 0:
            raise ValidationError(
                {"max_words_per_answer": "Max words manfiy bo'lishi mumkin emas."}
            )

    def __str__(self):
        return self.title or f"{self.section.title} | {self.get_task_type_display()}"


class ReadingItem(models.Model):
    task = models.ForeignKey(
        ReadingTask,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Task",
    )
    prompt = CKEditor5Field(
        blank=True,
        null=True,
        config_name="default",
        verbose_name="Item prompt",
    )
    short_label = models.CharField(
        max_length=32,
        blank=True,
        verbose_name="Qisqa label",
        help_text="Masalan: 12, A yoki Blank 3",
    )
    helper_text = models.CharField(max_length=255, blank=True, verbose_name="Yordamchi matn")
    order = models.PositiveIntegerField(default=0, verbose_name="Tartib")
    points = models.PositiveIntegerField(default=1, verbose_name="Ball")
    metadata = models.JSONField(default=dict, blank=True, verbose_name="Qo'shimcha item metadata")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Reading item"
        verbose_name_plural = "Reading itemlar"

    @property
    def display_label(self):
        return self.short_label or str(self.order + 1)

    def __str__(self):
        return self.short_label or f"{self.task} / item #{self.order + 1}"


class ReadingOption(models.Model):
    task = models.ForeignKey(
        ReadingTask,
        on_delete=models.CASCADE,
        related_name="shared_options",
        null=True,
        blank=True,
        verbose_name="Shared option task",
    )
    item = models.ForeignKey(
        ReadingItem,
        on_delete=models.CASCADE,
        related_name="options",
        null=True,
        blank=True,
        verbose_name="Item option",
    )
    option_key = models.CharField(
        max_length=64,
        blank=True,
        verbose_name="Option key",
        help_text="Matching yoki TF/NG tasklarda accepted answer shu key bilan solishtiriladi.",
    )
    label = models.CharField(max_length=16, blank=True, verbose_name="Ko'rinadigan label")
    text = models.CharField(max_length=255, verbose_name="Variant matni")
    order = models.PositiveIntegerField(default=0, verbose_name="Tartib")
    is_correct = models.BooleanField(
        default=False,
        verbose_name="To'g'ri javobmi",
        help_text="Faqat item-specific choice tasklarda ishlatiladi.",
    )
    metadata = models.JSONField(default=dict, blank=True, verbose_name="Qo'shimcha metadata")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Reading option"
        verbose_name_plural = "Reading optionlar"

    @property
    def parent_task(self):
        return self.item.task if self.item_id else self.task

    @property
    def normalized_key(self):
        source = self.option_key or self.label or self.text
        return normalize_reading_value(source)

    def clean(self):
        super().clean()
        if bool(self.task_id) == bool(self.item_id):
            raise ValidationError(
                "Reading option faqat bitta parentga tegishli bo'lishi kerak: task yoki item."
            )
        if self.task_id and self.is_correct:
            raise ValidationError(
                {"is_correct": "Shared optionlarda to'g'ri javob item accepted answer orqali belgilanadi."}
            )
        if self.task_id and self.task.task_type not in READING_TASK_SHARED_OPTION_TYPES:
            raise ValidationError(
                {"task": "Shared option faqat matching yoki claim-evaluation tasklarida ishlatiladi."}
            )
        if self.item_id and self.item.task.task_type not in READING_TASK_OPTION_TYPES:
            raise ValidationError(
                {"item": "Item option faqat multiple choice tasklarida ishlatiladi."}
            )

    def __str__(self):
        return self.label or self.option_key or self.text


class ReadingAcceptedAnswer(models.Model):
    item = models.ForeignKey(
        ReadingItem,
        on_delete=models.CASCADE,
        related_name="accepted_answers",
        verbose_name="Reading item",
    )
    value = models.CharField(
        max_length=255,
        verbose_name="Qabul qilinadigan javob",
        help_text="Text tasklarda to'liq javob, matching/claim tasklarda option key yoki label yoziladi.",
    )
    order = models.PositiveIntegerField(default=0, verbose_name="Tartib")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Qabul qilinadigan javob"
        verbose_name_plural = "Qabul qilinadigan javoblar"

    def __str__(self):
        return self.value


class ReadingResponse(models.Model):
    attempt = models.ForeignKey(
        "ExamAttempt",
        on_delete=models.CASCADE,
        related_name="reading_responses",
        verbose_name="Imtihon urinishi",
    )
    item = models.ForeignKey(
        ReadingItem,
        on_delete=models.CASCADE,
        related_name="responses",
        verbose_name="Reading item",
    )
    selected_option = models.ForeignKey(
        ReadingOption,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
        verbose_name="Tanlangan bitta variant",
    )
    selected_option_ids = models.JSONField(
        default=list,
        blank=True,
        verbose_name="Tanlangan bir nechta variant IDlari",
    )
    text_answer = models.TextField(blank=True, verbose_name="Matnli javob")
    is_flagged_for_review = models.BooleanField(default=False, verbose_name="Review uchun belgilangan")
    awarded_score = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=0,
        verbose_name="Berilgan ball",
    )
    is_graded = models.BooleanField(default=False, verbose_name="Baholangan")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("attempt", "item")
        ordering = ["item__task__order", "item__order", "id"]
        verbose_name = "Reading javob"
        verbose_name_plural = "Reading javoblar"
        indexes = [
            models.Index(fields=["attempt", "item"]),
        ]

    @property
    def is_answered(self):
        return bool(
            self.selected_option_id
            or self.selected_option_ids
            or (self.text_answer or "").strip()
        )

    def clean(self):
        super().clean()
        if self.attempt_id and self.item_id and self.attempt.exam_id != self.item.task.section.exam_id:
            raise ValidationError({"item": "Item ushbu urinishdagi imtihonga tegishli emas."})
        task_type = self.item.task.task_type if self.item_id else None
        if task_type in READING_TASK_OPTION_TYPES:
            if self.selected_option_id and self.selected_option.item_id != self.item_id:
                raise ValidationError({"selected_option": "Tanlangan option shu itemga tegishli emas."})
        elif task_type in READING_TASK_SHARED_OPTION_TYPES:
            if self.selected_option_id and self.selected_option.task_id != self.item.task_id:
                raise ValidationError({"selected_option": "Tanlangan option shu taskga tegishli emas."})
        elif task_type in READING_TASK_TEXT_TYPES:
            if self.selected_option_id or self.selected_option_ids:
                raise ValidationError("Text tasklarda option tanlab bo'lmaydi.")

    def __str__(self):
        return f"{self.attempt.student.username} -> {self.item}"


# --- QUIZ TIZIMI ---

class Quiz(models.Model):
    title = models.CharField(max_length=200, verbose_name="Quiz nomi")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='quizzes', null=True, blank=True,
                               help_text="Dars ichidagi quiz bo'lsa tanlang")
    exam_section = models.ForeignKey(ExamSection, on_delete=models.CASCADE, related_name='quizzes', null=True,
                                     blank=True, help_text="Imtihon ichidagi test bo'lsa tanlang")
    xp_reward = models.PositiveIntegerField(default=20, help_text="To'g'ri ishlagani uchun beriladigan XP")

    def __str__(self):
        return self.title

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.lesson and self.exam_section:
            raise ValidationError("Quiz imtihon qismlari bilan birga darsga ham birdaniga biriktirilishi mumkin emas.")
        if not self.lesson and not self.exam_section:
            raise ValidationError("Quiz kamida bitta dars yoki imtihon bo'limiga biriktirilishi shart.")

    class Meta:
        verbose_name = "Quiz"
        verbose_name_plural = "Quizlar"


class Question(models.Model):
    # Questions can belong either to a Quiz or to an ExamSection. 
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions', null=True, blank=True)
    exam_section = models.ForeignKey(ExamSection, on_delete=models.CASCADE, related_name='questions', null=True, blank=True)

    # Savol matnini ham CKEditor qildik, mabodo savol ichida rasm yoki qalin yozuv kerak bo'lib qolsa.
    text = CKEditor5Field(verbose_name="Savol matni", config_name='default')
    points = models.PositiveIntegerField(default=1, verbose_name="Savol bali")

    # Writing (ochiq javob) uchun so'z chegaralari. 0 = talab/chegara yo'q.
    min_word_count = models.PositiveIntegerField(
        default=0,
        verbose_name="Minimal so'z soni",
        help_text="Writing javobi uchun minimal so'z talabi (masalan 150). 0 = talab yo'q.",
    )
    max_word_count = models.PositiveIntegerField(
        default=0,
        verbose_name="Maksimal so'z soni",
        help_text="Writing javobi uchun yuqori chegara. 0 = cheksiz.",
    )

    def __str__(self):
        return str(self.text)[:50]  # Savolning bir qismini ko'rsatadi

    class Meta:
        verbose_name = "Savol"
        verbose_name_plural = "Savollar"


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=200, verbose_name="Variant matni")
    is_correct = models.BooleanField(default=False, verbose_name="To'g'ri javobmi?")

    def __str__(self):
        return self.text

    class Meta:
        verbose_name = "Variant"
        verbose_name_plural = "Variantlar"


# --- SERTIFIKAT VA IMTIHON NATIJALARI ---

class ExamAttemptQuerySet(models.QuerySet):
    def published_exam(self):
        return self.filter(exam__publication_status=Exam.Publication.PUBLISHED)


class ExamAttempt(models.Model):
    """
    Tracks a student's live attempt at an Exam.
    Replaces the simple ExamSubmission by tracking time and cheat warnings.
    """
    objects = ExamAttemptQuerySet.as_manager()
    from django.conf import settings
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='exam_attempts', verbose_name="O'quvchi")
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='attempts', verbose_name="Imtihon")
    attempt_number = models.PositiveIntegerField(default=1, verbose_name="Urinish raqami")
    input_revision = models.PositiveIntegerField(default=0, editable=False)
    review_revision = models.PositiveBigIntegerField(default=0, editable=False)
    answer_versions = models.JSONField(default=dict, editable=False)
    
    start_time = models.DateTimeField(auto_now_add=True)
    completed_time = models.DateTimeField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    
    blur_warnings = models.PositiveIntegerField(default=0, help_text="Sahifadan chiqib ketishlar soni (Anti-Cheat)")
    
    # Grading fields
    score = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Olingan jami ball")
    passed = models.BooleanField(default=False, verbose_name="O'tdi")
    is_reviewed = models.BooleanField(default=False, verbose_name="O'qituvchi tasdiqlaganmi?")
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name="Tekshirilgan vaqt")
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_exam_attempts',
        verbose_name="Tekshirgan o'qituvchi",
    )
    review_notes = models.TextField(blank=True, verbose_name="Yakuniy izoh")
    
    def __str__(self):
        return f"{self.student.username} - {self.exam.title} Attempt #{self.attempt_number}"
    
    class Meta:
        verbose_name = "Imtihon Urinishi (Attempt)"
        verbose_name_plural = "Imtihon Urinishlari"
        ordering = ['-attempt_number', '-id']
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'exam', 'attempt_number'],
                name='courses_examattempt_student_exam_attempt_uniq',
            ),
        ]
        indexes = [
            models.Index(fields=['student', 'exam', '-attempt_number']),
        ]

    @property
    def review_status(self):
        if self.is_reviewed:
            return "approved"
        if self.is_completed:
            return "pending"
        return "in_progress"

    @property
    def review_status_label(self):
        labels = {
            "approved": "Tasdiqlangan",
            "pending": "Tekshiruv kutilmoqda",
            "in_progress": "Jarayonda",
        }
        return labels[self.review_status]

    @property
    def time_limit_minutes(self):
        return self.exam.total_time_limit_minutes

    def get_deadline(self):
        if not self.start_time or not self.time_limit_minutes:
            return None
        return self.start_time + datetime.timedelta(minutes=self.time_limit_minutes)

    def is_time_limit_exceeded(self, *, now=None):
        deadline = self.get_deadline()
        if not deadline:
            return False
        now = now or timezone.now()
        return now >= deadline

    def ensure_section_reviews(self):
        created_reviews = []
        existing_section_ids = set(self.section_reviews.values_list('section_id', flat=True))
        for section in self.exam.sections.all():
            if section.id in existing_section_ids:
                continue
            created_reviews.append(
                ExamSectionReview(
                    attempt=self,
                    section=section,
                    awarded_score=0,
                )
            )
        if created_reviews:
            ExamSectionReview.objects.bulk_create(created_reviews)
        return self.section_reviews.select_related('section').order_by('section__order')

    def prefill_section_scores_from_answers(self):
        self.ensure_section_reviews()
        answer_totals = (
            self.answers
            .filter(question__exam_section__isnull=False)
            .values('question__exam_section')
            .annotate(total_score=Sum('awarded_score'))
        )
        totals_by_section = {
            row['question__exam_section']: row['total_score'] or 0
            for row in answer_totals
        }
        reading_totals = (
            self.reading_responses
            .values('item__task__section')
            .annotate(total_score=Sum('awarded_score'))
        )
        for row in reading_totals:
            section_id = row['item__task__section']
            totals_by_section[section_id] = totals_by_section.get(section_id, 0) + (row['total_score'] or 0)
        for review in self.section_reviews.select_related('section').all():
            auto_total = totals_by_section.get(review.section_id, 0)
            clamped_score = min(auto_total, review.section.max_score)
            if review.awarded_score != clamped_score:
                review.awarded_score = clamped_score
                review.save(update_fields=['awarded_score', 'updated_at'])

    # `calculate_total_score` shu yerda edi va olib tashlandi. Uni hech kim
    # chaqirmasdi — jonli yo'l `finalize_review()`, u esa ballni `update_fields`
    # bilan yozadi. O'lik nusxa esa `self.save()` ni argumentsiz chaqirar,
    # ya'ni `ExamAttempt` ning **butun qatorini** eskirgan nusxadan qayta
    # yozardi: `blur_warnings`, `is_completed`, `reviewed_by` va boshqalar
    # bilan birga. Uni chaqirgan birinchi odam aynan shu nuqsonni qaytarardi.

    def submit_for_review(self, *, submitted_at=None):
        submitted_at = submitted_at or timezone.now()
        self.is_completed = True
        self.completed_time = submitted_at
        self.is_reviewed = False
        self.reviewed_at = None
        self.reviewed_by = None
        self.passed = False
        self.score = 0
        self.save(
            update_fields=[
                'is_completed',
                'completed_time',
                'is_reviewed',
                'reviewed_at',
                'reviewed_by',
                'passed',
                'score',
            ]
        )
        # Prepare section-level scores so the instructor can review and approve them.
        self.ensure_section_reviews()
        self.prefill_section_scores_from_answers()

    @transaction.atomic
    def finalize_review(self, reviewed_by):
        from .exam_publication import publication_payload

        # Serialize explicit publication with the teacher's draft transaction.
        locked = type(self).objects.select_for_update().get(pk=self.pk)
        self.review_notes = locked.review_notes
        self.review_revision = locked.review_revision + 1
        self.save(update_fields=['review_revision'])
        self.ensure_section_reviews()
        reviews = list(self.section_reviews.select_related('section').order_by('section__order', 'section_id'))
        section_total = sum(review.awarded_score for review in reviews)
        exam_max = sum(sec.max_score for sec in self.exam.sections.all())

        if exam_max > 0:
            percentage_score = (section_total / exam_max) * 100
        else:
            percentage_score = 0

        self.score = round(percentage_score, 2)
        self.passed = self.score >= self.exam.passing_score
        self.is_reviewed = True
        self.reviewed_by = reviewed_by
        self.reviewed_at = timezone.now()
        self.save(update_fields=['score', 'passed', 'is_reviewed', 'reviewed_by', 'reviewed_at', 'updated_at'] if hasattr(self, 'updated_at') else ['score', 'passed', 'is_reviewed', 'reviewed_by', 'reviewed_at'])
        ExamResultPublication.objects.update_or_create(
            attempt=self, defaults={'payload': publication_payload(self, reviews)},
        )

        certificate = None
        certificate_created = False
        if self.passed:
            certificate, certificate_created = self.check_and_issue_certificate()
        return certificate, certificate_created

    def check_and_issue_certificate(self):
        from .completion_service import evaluate_course_completion

        certificate, created, _ = evaluate_course_completion(
            student=self.student,
            course=self.exam.course,
        )
        return certificate, created


class ExamResultPublication(models.Model):
    """Last explicitly approved result; draft edits cannot overwrite this row."""
    attempt = models.OneToOneField(ExamAttempt, on_delete=models.CASCADE, related_name='result_publication')
    payload = models.JSONField(editable=False)
    published_at = models.DateTimeField(auto_now=True)


class ExamSectionReview(models.Model):
    attempt = models.ForeignKey(
        ExamAttempt,
        on_delete=models.CASCADE,
        related_name='section_reviews',
        verbose_name="Imtihon urinishi",
    )
    section = models.ForeignKey(
        ExamSection,
        on_delete=models.CASCADE,
        related_name='attempt_reviews',
        verbose_name="Imtihon bo'limi",
    )
    awarded_score = models.DecimalField(max_digits=6, decimal_places=2, default=0, verbose_name="Berilgan ball")
    feedback = models.TextField(blank=True, verbose_name="O'qituvchi izohi")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Imtihon bo'limi bali"
        verbose_name_plural = "Imtihon bo'limi ballari"
        unique_together = ('attempt', 'section')
        ordering = ['section__order']

    def __str__(self):
        return f"{self.attempt.student.username} - {self.section.title}"


class ExamActionGate(models.Model):
    """One cancellation epoch per learner/exam, not one row per cancelled UUID."""
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    epoch = models.UUIDField(default=uuid.uuid4, editable=False)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['student', 'exam'], name='exam_action_gate_uniq')]


class ExamActionReceipt(models.Model):
    """Identity-only acknowledgement; no answer text, media bytes or grades."""
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    attempt = models.ForeignKey(ExamAttempt, on_delete=models.CASCADE, null=True)
    operation_id = models.UUIDField()
    command = models.CharField(max_length=16)
    payload_digest = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['student', 'exam', 'operation_id'], name='exam_operation_identity_uniq')]


class StudentAnswer(models.Model):
    """
    Granular answer tracking per question for an ExamAttempt.
    Handles Text (Writing), Audio URL (Speaking), or Choice ID (Reading/Listening).
    """
    attempt = models.ForeignKey(ExamAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='student_answers')
    
    # Support different answer types based on ExamSection type
    answer_text = models.TextField(blank=True, null=True, help_text="Writing yoki ochiq savollar uchun javob")
    selected_choice = models.ForeignKey(Choice, on_delete=models.SET_NULL, null=True, blank=True)
    # Legacy: ilgari bu yerda storage'ning to'g'ridan-to'g'ri public havolasi
    # turardi. Endi yozilmaydi — o'rniga `audio_key` + `audio_playback_url`.
    audio_file_url = models.URLField(blank=True, null=True, help_text="Legacy: eski public havola (endi ishlatilmaydi)")
    # Private speaking yozuvining storage kaliti; havola `audio_playback_url`
    # orqali ruxsat tekshiradigan view'ga boradi (A0b).
    audio_key = models.CharField(max_length=255, blank=True, default="", help_text="Private storage'dagi speaking yozuvi kaliti")
    
    # Grading
    awarded_score = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="O'qituvchi qo'ygan yoki avto tekshirilgan ball")
    is_graded = models.BooleanField(default=False, help_text="O'qituvchi tekshirib balldan qoniqdimi?")
    grader_feedback = models.TextField(blank=True, default="", help_text="O'qituvchining shu javobga (esse/yozuv) alohida izohi")
    is_flagged_for_review = models.BooleanField(default=False, help_text="O'quvchi keyin qaytish uchun belgiladi (review flag)")
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def is_answered(self):
        return bool(
            self.selected_choice_id
            or (self.answer_text or "").strip()
            or self.audio_key
            or self.audio_file_url
        )

    @property
    def audio_playback_url(self):
        """Speaking yozuvining ruxsat tekshiradigan havolasi (bo'sh bo'lsa '')."""
        if not self.audio_key or not self.pk:
            return ""
        from django.urls import reverse

        return reverse("exam_answer_audio", args=[self.pk])

    @property
    def word_count(self):
        return len([token for token in (self.answer_text or "").strip().split() if token])

    def __str__(self):
        return f"Answer by {self.attempt.student.username} for Q: {self.question.id}"


# --- QUIZ NATIJALARI ---

class QuizAttempt(models.Model):
    """
    Tracks a student's attempt at a lesson Quiz.
    """
    from django.conf import settings
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='quiz_attempts')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    score = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Foizdagi ball (0-100)")
    total_correct = models.PositiveIntegerField(default=0)
    total_questions = models.PositiveIntegerField(default=0)
    xp_earned = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.username} - {self.quiz.title} ({self.score}%)"

    class Meta:
        verbose_name = "Quiz Urinishi"
        verbose_name_plural = "Quiz Urinishlari"
        ordering = ['-completed_at']


class QuizAnswer(models.Model):
    """
    Individual answer for each question in a QuizAttempt.
    """
    attempt = models.ForeignKey(QuizAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_choice = models.ForeignKey(Choice, on_delete=models.CASCADE)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return f"Q{self.question.id}: {'✅' if self.is_correct else '❌'}"

    class Meta:
        verbose_name = "Quiz Javobi"
        verbose_name_plural = "Quiz Javoblari"
        unique_together = ('attempt', 'question')


class Certificate(models.Model):
    # Dasturni yakunlagandagi sertifikat hujjati
    from django.conf import settings
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='course_certificates', verbose_name="O'quvchi")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='certificates', verbose_name="Kurs darajasi")
    issued_at = models.DateTimeField(auto_now_add=True, verbose_name="Berilgan sana")
    certificate_id = models.CharField(max_length=50, unique=True, verbose_name="Sertifikat ID")
    final_score = models.PositiveIntegerField(verbose_name="Yakuniy ball")

    # Ochiq tekshiruv (PUB1.5c): eski `certificate_id` o'quvchi va kurs ID'sini o'z
    # ichiga oladi va 24 bitli qo'shimchasi taxmin qilinadi. Yangi tekshiruv faqat
    # tasodifiy `public_token` orqali va eng kam ma'lumot bilan. Qaror va holat
    # o'zgarishi `courses/certificate_verifier.py`da.
    PUBLIC_HIDDEN = "hidden"
    PUBLIC_VERIFIABLE = "verifiable"
    PUBLIC_REVOKED = "revoked"
    PUBLIC_STATUS_CHOICES = [
        (PUBLIC_HIDDEN, "Yashirin — tekshiruvda topilmaydi"),
        (PUBLIC_VERIFIABLE, "Tekshirish mumkin"),
        (PUBLIC_REVOKED, "Bekor qilingan"),
    ]
    NAME_FULL = "full"
    NAME_ABBREVIATED = "abbreviated"
    NAME_OMITTED = "omitted"
    NAME_MODE_CHOICES = [
        (NAME_FULL, "To'liq ism"),
        (NAME_ABBREVIATED, "Qisqartirilgan (Ali V.)"),
        (NAME_OMITTED, "Ism ko'rsatilmaydi"),
    ]
    public_token = models.CharField(
        max_length=64, unique=True, null=True, blank=True, editable=False,
        verbose_name="Ochiq tekshiruv kodi",
    )
    public_status = models.CharField(
        max_length=20, choices=PUBLIC_STATUS_CHOICES, default=PUBLIC_VERIFIABLE, verbose_name="Ochiq holat",
    )
    public_name_mode = models.CharField(
        max_length=20, choices=NAME_MODE_CHOICES, default=NAME_ABBREVIATED, verbose_name="Ismni ko'rsatish",
    )
    revoked_at = models.DateTimeField(null=True, blank=True, verbose_name="Bekor qilingan vaqt")
    revocation_reason = models.CharField(
        max_length=240, blank=True, default="", verbose_name="Bekor qilish sababi (ochiq ko'rsatilmaydi)",
    )
    verification_revision = models.PositiveIntegerField(default=0, verbose_name="Tekshiruv revizioni")

    def __str__(self):
        return f"{self.student.username} - {self.course.title} Sertifikati"

    class Meta:
        verbose_name = "Sertifikat"
        verbose_name_plural = "Sertifikatlar"
        unique_together = ('student', 'course')
