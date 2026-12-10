from urllib.parse import urlencode

from django.contrib import messages
from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.db.models import prefetch_related_objects
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import redirect, render

from courses.authoring_service import AuthoringConflict
from courses.exam_authoring_service import exam_revision
from courses.exam_content_service import (
    ExamContentInvalid, ExamContentOutsideScope, change_exam_content, resolve_content_target,
)
from courses.models import ExamSection


LABELS = {
    "section": "Bo‘lim", "question": "Oddiy savol", "choice": "Javob varianti",
    "passage": "Matn", "task": "Topshiriq", "item": "Savol", "shared_option": "Umumiy variant",
    "option": "Javob varianti", "answer": "Qabul qilinadigan javob",
}


def _id(values, name):
    items = values.getlist(name)
    if not items:
        return None
    if len(items) != 1 or not items[0].isascii() or not items[0].isdecimal() or len(items[0]) > 18:
        raise Http404
    return int(items[0])


def _tree_links(sections, selected, url):
    for section in sections:
        section.contents_url = url(section=section.pk)
        section.edit_url = url(kind="section", row=section.pk)
        if section != selected:
            continue
        section.add_question_url = url(section=section.pk, kind="question")
        section.add_task_url = url(section=section.pk, kind="task")
        section.add_passage_url = url(section=section.pk, kind="passage")
        section.is_structured = section.section_type in ExamSection.STRUCTURED_SECTION_TYPES
        section.allows_choices = section.section_type not in {"writing", "speaking"}
        for passage in section.reading_passages.all():
            passage.edit_url = url(section=section.pk, kind="passage", row=passage.pk)
        for question in section.questions.all():
            question.edit_url = url(section=section.pk, kind="question", row=question.pk)
            question.add_choice_url = url(section=section.pk, kind="choice", parent=question.pk)
            for choice in question.choices.all():
                choice.edit_url = url(section=section.pk, kind="choice", parent=question.pk, row=choice.pk)
        for task in section.reading_tasks.all():
            task.edit_url = url(section=section.pk, kind="task", row=task.pk)
            task.add_item_url = url(section=section.pk, kind="item", parent=task.pk)
            task.add_shared_option_url = url(section=section.pk, kind="shared_option", parent=task.pk)
            for option in task.shared_options.all():
                option.edit_url = url(section=section.pk, kind="shared_option", parent=task.pk, row=option.pk)
            for item in task.items.all():
                item.edit_url = url(section=section.pk, kind="item", parent=task.pk, row=item.pk)
                item.add_option_url = url(section=section.pk, kind="option", parent=item.pk)
                item.add_answer_url = url(section=section.pk, kind="answer", parent=item.pk)
                for option in item.options.all():
                    option.edit_url = url(section=section.pk, kind="option", parent=item.pk, row=option.pk)
                for answer in item.accepted_answers.all():
                    answer.edit_url = url(section=section.pk, kind="answer", parent=item.pk, row=answer.pk)


def exam_content_editor(request, exam, workflow_urls, backoffice_context):
    base = workflow_urls["content"]

    def url(**params):
        return base + ("&" + urlencode(params) if params else "")

    section_id = _id(request.GET, "section")
    parent_id = _id(request.GET, "parent")
    row_id = _id(request.GET, "row")
    kinds = request.GET.getlist("kind")
    if len(kinds) > 1 or (kinds and kinds[0] not in LABELS):
        raise Http404
    kind = kinds[0] if kinds else ""
    if not kind and (parent_id is not None or row_id is not None):
        raise Http404
    selected_id = row_id if kind == "section" else section_id
    read_only = exam.is_published or exam.attempts.exists()
    editor_revision = exam_revision(request.user, exam.course, exam)
    form, issue, status = None, "", 200

    if kind and (request.method == "POST" or not read_only):
        try:
            scope = {"kind": kind, "section_id": section_id, "parent_id": parent_id, "row_id": row_id}
            target = resolve_content_target(exam, **scope)
            if request.method == "POST":
                editor_revision = request.POST.get("editor_revision", "")
                action = request.POST.get("action")
                if any(len(values) > 1 for _, values in request.FILES.lists()):
                    return HttpResponseBadRequest("Har bir maydon uchun bitta faylni tanlang.")
                saved = change_exam_content(
                    actor=request.user, course_id=exam.course_id, exam_id=exam.pk, **scope,
                    expected_revision=editor_revision, action=action, data=request.POST, files=request.FILES,
                    request=request,
                )
                messages.success(request, {"delete": "Olib tashlandi.", "save": "Qoralama saqlandi."}.get(action, "Tartib yangilandi."))
                if kind == "section":
                    selected_id = saved.pk if saved else None
                return redirect(url(section=selected_id) if selected_id else base)
            form = target.form()
        except (ObjectDoesNotExist, ExamContentOutsideScope):
            raise Http404 from None
        except ExamContentInvalid as error:
            form, status = error.form, 400
        except ValidationError as error:
            issue = " ".join(error.messages)
            read_only = read_only or getattr(error, "code", None) in {"already_published", "in_use"}
            status = 409 if isinstance(error, AuthoringConflict) or read_only else 400
            if not read_only:
                form = target.form(request.POST, request.FILES)
    elif request.method == "POST":
        return HttpResponseBadRequest("Tahrirlanadigan tarkibni tanlang.")

    sections = list(exam.sections.order_by("order", "pk"))
    selected = next((section for section in sections if section.pk == selected_id), None)
    if selected_id is not None and selected is None:
        raise Http404
    if selected is None and sections and not kind:
        selected = sections[0]
    if selected:
        prefetch_related_objects(
            [selected], "questions__choices", "reading_passages", "reading_tasks__shared_options",
            "reading_tasks__items__options", "reading_tasks__items__accepted_answers",
        )
    _tree_links(sections, selected, url)
    return render(request, "backoffice/exam_content.html", {
        **backoffice_context, "exam": exam, "workflow_urls": workflow_urls,
        "sections": sections, "selected": selected, "content_form": form,
        "content_label": LABELS.get(kind, ""), "content_id": row_id, "content_kind": kind,
        "content_read_only": read_only, "content_error": issue, "editor_revision": editor_revision,
        "add_section_url": url(kind="section"),
        "cancel_url": url(section=selected.pk) if selected else base,
    }, status=status)
