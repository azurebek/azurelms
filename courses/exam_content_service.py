"""Draft-only writes to the existing exam content tree."""

from dataclasses import dataclass

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Max

from core.audit import record_audit_event
from .authoring_service import _actor, _check_revision, _course
from .exam_authoring_service import ExamInUse, exam_revision
from .exam_content_forms import (
    AnswerContentForm, ChoiceContentForm, ItemContentForm, ItemOptionContentForm, PassageContentForm,
    QuestionContentForm, SectionContentForm, SharedOptionContentForm, TaskContentForm,
)
from .models import Exam, ExamSection, ReadingAcceptedAnswer, ReadingItem, normalize_reading_value


MEDIA_FIELDS = {
    "section": ("listening_audio", "audio_upload", "remove_audio"),
    "task": ("diagram_image", "diagram_upload", "remove_diagram"),
}


class ExamContentInvalid(Exception):
    def __init__(self, form):
        self.form = form


class ExamContentOutsideScope(Exception):
    pass


@dataclass
class ContentTarget:
    model_form: type
    instance: object
    section: ExamSection | None

    def form(self, data=None, files=None):
        return self.model_form(data, files, instance=self.instance)


def _row(form, siblings, row_id, **parent):
    if row_id is not None:
        return siblings.get(pk=row_id)
    order = {}
    if hasattr(siblings.model, "order"):
        latest = siblings.aggregate(last=Max("order"))["last"]
        order["order"] = 0 if latest is None else latest + 1
    return siblings.model(**parent, **order)


def resolve_content_target(exam, *, kind, section_id=None, parent_id=None, row_id=None):
    if kind == "section" and section_id is None and parent_id is None:
        return ContentTarget(SectionContentForm, _row(SectionContentForm, exam.sections, row_id, exam=exam), None)
    if section_id is None:
        raise ExamContentOutsideScope
    section = exam.sections.get(pk=section_id)
    if kind == "question" and parent_id is None and not section.reading_tasks.exists():
        return ContentTarget(QuestionContentForm, _row(QuestionContentForm, section.questions, row_id, exam_section=section), section)
    if kind == "choice" and section.section_type not in {"writing", "speaking"}:
        parent = section.questions.get(pk=parent_id)
        return ContentTarget(ChoiceContentForm, _row(ChoiceContentForm, parent.choices, row_id, question=parent), section)
    if section.section_type not in ExamSection.STRUCTURED_SECTION_TYPES:
        raise ExamContentOutsideScope
    if kind == "passage" and parent_id is None:
        return ContentTarget(PassageContentForm, _row(PassageContentForm, section.reading_passages, row_id, section=section), section)
    if kind == "task" and parent_id is None and not section.questions.exists():
        return ContentTarget(TaskContentForm, _row(TaskContentForm, section.reading_tasks, row_id, section=section), section)
    if kind in {"item", "shared_option"}:
        task = section.reading_tasks.get(pk=parent_id)
        if kind == "item":
            return ContentTarget(ItemContentForm, _row(ItemContentForm, task.items, row_id, task=task), section)
        if task.uses_shared_options:
            return ContentTarget(SharedOptionContentForm, _row(SharedOptionContentForm, task.shared_options, row_id, task=task), section)
    if kind in {"option", "answer"}:
        item = ReadingItem.objects.select_related("task").get(pk=parent_id, task__section=section)
        if kind == "option" and item.task.expects_item_options:
            return ContentTarget(ItemOptionContentForm, _row(ItemOptionContentForm, item.options, row_id, item=item), section)
        if kind == "answer" and (item.task.expects_text_answers or item.task.uses_shared_options):
            return ContentTarget(AnswerContentForm, _row(AnswerContentForm, item.accepted_answers, row_id, item=item), section)
    raise ExamContentOutsideScope


def _locked_draft(actor, course_id, exam_id, expected_revision):
    actor = _actor(actor)
    course = _course(actor, course_id)
    exam = Exam.objects.select_for_update().get(pk=exam_id, course=course)
    if exam.attempts.exists():
        raise ExamInUse()
    if exam.is_published:
        raise ValidationError("Tarkib tahriri faqat qoralamada ochiq.", code="already_published")
    _check_revision(expected_revision, exam_revision(actor, course, exam))
    return actor, exam


def _audit_mutation(actor, exam, request, action, *, kind, row_id):
    exam.authoring_revision += 1
    exam.save(update_fields=["authoring_revision"])
    record_audit_event(
        action=f"exam.content.{action}", actor=actor, target=exam, request=request,
        reason="Imtihon qoralamasining tarkibi tahrirlandi.",
        after={"kind": kind, "id": row_id, "revision": exam.authoring_revision},
    )


def _shared_key(task, key):
    return normalize_reading_value(
        key, case_sensitive=task.case_sensitive_grading, punctuation_sensitive=task.punctuation_sensitive,
    )


def _used_shared_key(option, replacement=None):
    task = option.task
    previous = _shared_key(task, option.option_key or option.label or option.text)
    if replacement is not None and previous == _shared_key(task, replacement):
        return False
    return any(
        _shared_key(task, value) == previous
        for value in ReadingAcceptedAnswer.objects.filter(item__task=task).values_list("value", flat=True)
    )


def _delete_upload_after_commit(storage, name):
    if name:
        transaction.on_commit(lambda: storage.delete(name), robust=True)


@transaction.atomic
def change_exam_content(*, actor, course_id, exam_id, expected_revision, kind, section_id=None,
                        parent_id=None, row_id=None, action, data, files=None, request=None):
    actor, exam = _locked_draft(actor, course_id, exam_id, expected_revision)
    target = resolve_content_target(exam, kind=kind, section_id=section_id, parent_id=parent_id, row_id=row_id)
    instance = target.instance
    if action in {"up", "down"} and kind == "section" and row_id is not None:
        ordered = list(exam.sections.order_by("order", "pk"))
        position = next(index for index, section in enumerate(ordered) if section.pk == row_id)
        adjacent = position + (-1 if action == "up" else 1)
        if 0 <= adjacent < len(ordered):
            ordered[position], ordered[adjacent] = ordered[adjacent], ordered[position]
            for index, section in enumerate(ordered):
                section.order = index
            ExamSection.objects.bulk_update(ordered, ["order"])
            _audit_mutation(actor, exam, request, "reorder", kind=kind, row_id=row_id)
        return instance

    if action == "delete" and row_id is not None and data.get("confirmed") == "yes":
        if kind == "passage" and instance.tasks.exists():
            raise ValidationError("Bu matn topshiriqqa biriktirilgan. Avval topshiriqdagi matn tanlovini o‘zgartiring.")
        if kind == "shared_option" and _used_shared_key(instance):
            raise ValidationError("Bu variant javob sifatida belgilangan. Avval tegishli javobni o‘zgartiring.")
        if kind in MEDIA_FIELDS:
            field = getattr(instance, MEDIA_FIELDS[kind][0])
            _delete_upload_after_commit(field.storage, field.name)
        if kind == "section":
            for task in instance.reading_tasks.exclude(diagram_image=""):
                _delete_upload_after_commit(task.diagram_image.storage, task.diagram_image.name)
        instance.delete()
        _audit_mutation(actor, exam, request, "delete", kind=kind, row_id=row_id)
        return None
    if action != "save":
        raise ValidationError("Imtihon amali tanilmadi yoki tasdiqlanmadi.")

    # Keep the original key before ModelForm._post_clean mutates its instance.
    original_shared = (target.model_form._meta.model.objects.get(pk=row_id)
                       if kind == "shared_option" and row_id is not None else None)
    form = target.form(data, files)
    if hasattr(data, "getlist") and any(len(data.getlist(name)) > 1 for name in form.fields):
        raise ValidationError("Bir xil maydon takror yuborilgan. Sahifani yangilang.")
    if not form.is_valid():
        raise ExamContentInvalid(form)
    saved = form.save(commit=False)
    if original_shared and _used_shared_key(original_shared, saved.option_key or saved.label or saved.text):
        form.add_error("option_key", "Bu kalit javobda ishlatilgan. Avval tegishli javobni o‘zgartiring.")
        raise ExamContentInvalid(form)
    if saved.pk and not form.has_changed():
        return saved

    media_name, upload_name, remove_name = MEDIA_FIELDS.get(kind, ("", "", ""))
    media = getattr(saved, media_name) if media_name else None
    previous_name = media.name if media is not None else ""
    upload = form.cleaned_data.get(upload_name)
    if media is not None and (upload or form.cleaned_data.get(remove_name)):
        setattr(saved, media_name, upload or "")
    try:
        saved.save()
        _audit_mutation(actor, exam, request, "save", kind=kind, row_id=saved.pk)
    except Exception:
        if upload:
            current = getattr(saved, media_name)
            if current._committed and current.name != previous_name:
                current.storage.delete(current.name)
        raise
    if media is not None and previous_name != getattr(saved, media_name).name:
        _delete_upload_after_commit(media.storage, previous_name)
    return saved
