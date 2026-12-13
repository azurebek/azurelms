from django import forms
from django.core.exceptions import ValidationError
from django.utils.html import strip_tags

from core.backoffice_forms import ExamSectionBackofficeForm
from core.rich_content_policy import sanitize_public_editorial
from core.upload_validation import validate_upload

from .exam_readiness import DISPLAY_VARIANTS
from .models import (
    Choice, ExamSection, Question, ReadingAcceptedAnswer, ReadingItem, ReadingOption, ReadingPassage, ReadingTask,
)


class ExamContentForm(forms.ModelForm):
    rich_fields = ()

    def clean(self):
        cleaned = super().clean()
        for name in self.rich_fields:
            if cleaned.get(name):
                cleaned[name] = sanitize_public_editorial(cleaned[name])
                if self.fields[name].required and not strip_tags(cleaned[name]).strip():
                    self.add_error(name, "Matn kiriting.")
        return cleaned


class SectionContentForm(ExamContentForm):
    audio_upload = forms.FileField(
        label="Audio fayl", required=False, widget=forms.FileInput(attrs={"accept": "audio/*"}),
        help_text="25 MB gacha. MP3, WAV, OGG, WebM yoki M4A.",
    )
    remove_audio = forms.BooleanField(label="Saqlangan audio faylini olib tashlash", required=False)
    rich_fields = ("instructions", "reading_text")

    class Meta(ExamSectionBackofficeForm.Meta):
        fields = (*ExamSectionBackofficeForm.Meta.fields, "audio_play_limit")
        widgets = {
            name: widget for name, widget in ExamSectionBackofficeForm.Meta.widgets.items()
            if name not in ("instructions", "reading_text")
        }
        labels = {**ExamSectionBackofficeForm.Meta.labels, "media_url": "Mavjud audio havolasi"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.listening_audio:
            self.fields.pop("remove_audio")
        self.fields["section_type"].widget.attrs["data-exam-section-type"] = ""

    def clean_audio_upload(self):
        upload = self.cleaned_data.get("audio_upload")
        if upload:
            validate_upload(upload, profile="audio", field_label="Audio fayl")
        return upload

    def clean(self):
        cleaned = super().clean()
        section_type = cleaned.get("section_type")
        if cleaned.get("audio_upload") and cleaned.get("remove_audio"):
            self.add_error("audio_upload", "Yangisini yuklash yoki eskisini olib tashlashdan birini tanlang.")
        if section_type and section_type != "listening" and (
            cleaned.get("audio_upload") or (self.instance.listening_audio and not cleaned.get("remove_audio"))
        ):
            self.add_error("section_type", "Audio fayl faqat eshitish bo‘limiga tegishli.")
        if self.instance.pk and section_type not in ExamSection.STRUCTURED_SECTION_TYPES and (
            self.instance.reading_passages.exists() or self.instance.reading_tasks.exists()
        ):
            self.add_error("section_type", "Avval shu bo‘limdagi matn va topshiriqlarni olib tashlang.")
        return cleaned


class QuestionContentForm(ExamContentForm):
    rich_fields = ("text",)

    class Meta:
        model = Question
        fields = ("text", "points", "min_word_count", "max_word_count")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.exam_section.section_type != "writing":
            self.fields.pop("min_word_count")
            self.fields.pop("max_word_count")

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("max_word_count") and cleaned.get("min_word_count", 0) > cleaned["max_word_count"]:
            self.add_error("max_word_count", "Maksimal so‘z soni minimal qiymatdan kam bo‘lmasin.")
        return cleaned


class ChoiceContentForm(forms.ModelForm):
    class Meta:
        model = Choice
        fields = ("text", "is_correct")


class PassageContentForm(ExamContentForm):
    paragraph_labels = forms.CharField(
        label="Paragraf belgilari", required=False, max_length=2000,
        help_text="Belgilarni vergul bilan ajrating. Masalan, A, B, C.",
    )
    rich_fields = ("body",)

    class Meta:
        model = ReadingPassage
        fields = ("title", "body", "paragraph_labels", "order")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        labels = self.instance.paragraph_labels
        self.initial["paragraph_labels"] = ", ".join(map(str, labels)) if isinstance(labels, list) else labels

    def clean_paragraph_labels(self):
        labels = [part.strip() for part in self.cleaned_data["paragraph_labels"].split(",") if part.strip()]
        if len(set(labels)) != len(labels):
            raise ValidationError("Paragraf belgilari takrorlanmasin.")
        return labels


class TaskContentForm(ExamContentForm):
    diagram_upload = forms.ImageField(label="Diagramma rasmi", required=False, widget=forms.FileInput())
    remove_diagram = forms.BooleanField(label="Saqlangan diagrammani olib tashlash", required=False)
    rich_fields = ("instructions", "body")

    class Meta:
        model = ReadingTask
        fields = (
            "title", "task_type", "display_variant", "passage", "instructions", "body", "order",
            "question_from", "question_to", "max_selections_per_item", "max_words_per_answer",
            "allow_option_reuse", "allow_review_flag", "case_sensitive_grading", "punctuation_sensitive",
            "diagram_alt",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["passage"].queryset = self.instance.section.reading_passages.all()
        self.fields["body"].help_text = "Jadval, sxema yoki diagrammani matn muharriri orqali kiriting."
        self.fields["task_type"].widget.attrs["data-exam-task-type"] = ""
        self.original_type = self.instance.task_type
        if not self.instance.diagram_image:
            self.fields.pop("remove_diagram")

    def clean_diagram_upload(self):
        upload = self.cleaned_data.get("diagram_upload")
        if upload:
            validate_upload(upload, profile="image", field_label="Diagramma rasmi")
        return upload

    def clean(self):
        cleaned = super().clean()
        task_type = cleaned.get("task_type")
        variant = cleaned.get("display_variant")
        if variant and variant not in DISPLAY_VARIANTS.get(task_type, ()):
            self.add_error("display_variant", "Ko‘rinish savol turiga mos bo‘lsin.")
        if self.instance.pk and task_type and task_type != self.original_type and (
            self.instance.items.exists() or self.instance.shared_options.exists()
        ):
            self.add_error("task_type", "Turni o‘zgartirishdan oldin ichki savol va variantlarni olib tashlang.")
        diagram = cleaned.get("diagram_upload") or (self.instance.diagram_image and not cleaned.get("remove_diagram"))
        if cleaned.get("diagram_upload") and cleaned.get("remove_diagram"):
            self.add_error("diagram_upload", "Yangisini yuklash yoki eskisini olib tashlashdan birini tanlang.")
        if diagram and task_type != "diagram_label":
            self.add_error("task_type", "Rasm biriktirmasi diagramma savollariga tegishli.")
        if diagram and not cleaned.get("diagram_alt"):
            self.add_error("diagram_alt", "Diagrammani ko‘ra olmaydigan o‘quvchi uchun tavsif yozing.")
        return cleaned


class ItemContentForm(ExamContentForm):
    rich_fields = ("prompt",)

    class Meta:
        model = ReadingItem
        fields = ("prompt", "short_label", "helper_text", "order", "points")


class SharedOptionContentForm(forms.ModelForm):
    class Meta:
        model = ReadingOption
        fields = ("option_key", "label", "text", "order")


class ItemOptionContentForm(forms.ModelForm):
    class Meta:
        model = ReadingOption
        fields = ("label", "text", "order", "is_correct")


class AnswerContentForm(forms.ModelForm):
    class Meta:
        model = ReadingAcceptedAnswer
        fields = ("value", "order")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        task = self.instance.item.task
        if task.uses_shared_options:
            self.fields["value"] = forms.ChoiceField(label="Qabul qilinadigan variant", choices=[
                (option.option_key or option.label or option.text, f"{option.label} {option.text}".strip())
                for option in task.shared_options.all()
            ])
