"""Read-only validation of the stored exam tree before publication."""

from django.core.exceptions import ValidationError
from django.utils.html import strip_tags

from .exam_media import listening_media_url
from .models import Exam, ExamSection, normalize_reading_value


DISPLAY_VARIANTS = {
    "matching": {"matching_information", "matching_headings", "matching_features", "matching_sentence_endings"},
    "text_input": {"sentence_completion", "short_answer"},
    "structured_gap_fill": {"summary_completion", "note_completion", "table_completion", "flowchart_completion"},
    "diagram_label": {"diagram_labels"},
}
CLAIM_KEYS = {
    "true_false_not_given": {"true", "false", "not given"},
    "yes_no_not_given": {"yes", "no", "not given"},
}


def _model_errors(row):
    try:
        row.full_clean()
    except ValidationError as error:
        return error.messages
    return []


def _normalized(task, value):
    return normalize_reading_value(
        value, case_sensitive=task.case_sensitive_grading, punctuation_sensitive=task.punctuation_sensitive,
    )


def _option_key(task, option):
    return _normalized(task, option.option_key or option.label or option.text)


def _item_errors(item, task, shared_keys):
    errors = _model_errors(item)
    choices = list(item.options.all())
    answers = list(item.accepted_answers.all())
    if not item.points:
        errors.append("Savol bali kamida 1 bo‘lishi kerak.")
    if not (item.prompt and strip_tags(item.prompt).strip()) and not (
        (task.body or task.diagram_image) and item.short_label.strip()
    ):
        errors.append("Savol matni yoki topshiriq matnidagi belgi kerak.")
    for option in choices:
        errors.extend(_model_errors(option))
    accepted = {_normalized(task, answer.value) for answer in answers}
    if task.expects_item_options:
        keys = {_option_key(task, option) for option in choices}
        if "" in keys or len(keys) != len(choices) or len(choices) < 2:
            errors.append("Kamida ikkita farqli, bo‘sh bo‘lmagan variant kerak.")
        correct = sum(option.is_correct for option in choices)
        if task.task_type == "single_choice" and correct != 1:
            errors.append("Bitta to‘g‘ri variantni belgilang.")
        if task.task_type == "multiple_choice" and not 2 <= correct <= task.max_selections_per_item:
            errors.append("To‘g‘ri variantlar soni kamida ikkita va tanlov limitidan oshmasligi kerak.")
        if task.task_type == "multiple_choice" and task.max_selections_per_item > len(choices):
            errors.append("Tanlov limiti variantlar sonidan oshmasligi kerak.")
        if answers:
            errors.append("Bu turda javob variantlar orqali belgilanadi.")
    elif task.uses_shared_options:
        if not accepted or "" in accepted or not accepted <= shared_keys:
            errors.append("Qabul qilinadigan javoblar umumiy variant kalitlariga mos bo‘lsin.")
    elif task.expects_text_answers:
        if not accepted or "" in accepted:
            errors.append("Kamida bitta mazmunli to‘g‘ri javob kiriting.")
        if task.max_words_per_answer and any(len(answer.value.split()) > task.max_words_per_answer for answer in answers):
            errors.append("To‘g‘ri javob topshiriqdagi so‘z chegarasidan oshgan.")
    return errors


def _task_errors(task):
    errors = _model_errors(task)
    options = list(task.shared_options.all())
    items = list(task.items.all())
    keys = {_option_key(task, option) for option in options}
    if task.display_variant and task.display_variant not in DISPLAY_VARIANTS.get(task.task_type, ()):
        errors.append("Ko‘rinish tanlangan savol turiga mos kelmaydi.")
    if not items:
        errors.append("Topshiriqqa kamida bitta savol qo‘shing.")
    if task.task_type == "diagram_label" and not (task.diagram_image or task.body):
        errors.append("Diagramma yoki uning ko‘rinishini kiriting.")
    if task.diagram_image and (task.task_type != "diagram_label" or not task.diagram_alt.strip()):
        errors.append("Rasm diagramma topshirig‘iga tegishli bo‘lsin va matnli tavsifi bo‘lsin.")
    if task.diagram_image and not task.diagram_image.storage.exists(task.diagram_image.name):
        errors.append("Diagramma rasmi fayl omboridan topilmadi.")
    if bool(task.question_from) != bool(task.question_to) or (
        task.question_from and task.question_to - task.question_from + 1 != len(items)
    ):
        errors.append("Raqamlar oralig‘i savollar soniga mos bo‘lsin.")
    if task.uses_shared_options and (len(keys) < 2 or "" in keys or len(keys) != len(options)):
        errors.append("Kamida ikkita farqli umumiy variant kaliti kerak.")
    if task.task_type == "matching" and not task.allow_option_reuse and len(items) > len(keys):
        errors.append("Variantlar bir marta ishlatilsa, ularning soni savollar sonidan kam bo‘lmasin.")
    expected = CLAIM_KEYS.get(task.task_type)
    if expected and keys != {_normalized(task, key) for key in expected}:
        errors.append("Tasdiq savolida uchta standart javob varianti bo‘lishi kerak.")
    for option in options:
        errors.extend(_model_errors(option))
    for index, item in enumerate(items, 1):
        errors.extend(f"{index}-savol: {error}" for error in _item_errors(item, task, keys))
    return errors


def _section_errors(section, request):
    errors = _model_errors(section)
    tasks = list(section.reading_tasks.all())
    questions = list(section.questions.all())
    passages = list(section.reading_passages.all())
    if not section.time_limit_minutes or not section.max_score:
        errors.append("Bo‘lim vaqti va maksimal bali 0 dan katta bo‘lishi kerak.")
    if not strip_tags(section.instructions or "").strip():
        errors.append("Bo‘lim uchun ko‘rsatma yozing.")
    if not questions and not tasks:
        errors.append("Bo‘limga kamida bitta savol qo‘shing.")
    if section.section_type == "listening" and not (section.media_url or section.listening_audio):
        errors.append("Eshitish bo‘limiga audio manbasi kerak.")
    if section.listening_audio and not section.listening_audio.storage.exists(section.listening_audio.name):
        errors.append("Audio fayli ombordan topilmadi.")
    if request and section.section_type == "listening" and section.media_url and not listening_media_url(section, request):
        errors.append("Tinglash uchun shu saytning audio manzilini kiriting yoki audio fayl yuklang.")
    if section.section_type not in ExamSection.STRUCTURED_SECTION_TYPES and (tasks or passages):
        errors.append("Matn va murakkab topshiriqlar o‘qish yoki eshitish bo‘limiga tegishli.")
    if tasks and questions:
        errors.append("Bitta bo‘limga oddiy savollar va murakkab topshiriqlarni aralashtirmang.")
    if section.section_type == "reading" and not (
        strip_tags(section.reading_text or "").strip() or any(strip_tags(passage.body or "").strip() for passage in passages)
    ):
        errors.append("O‘qish uchun matn kiriting.")
    for passage in passages:
        errors.extend(_model_errors(passage))
        if not strip_tags(passage.body or "").strip():
            errors.append("Qo‘shilgan matnning mazmuni bo‘sh.")
    for index, task in enumerate(tasks, 1):
        errors.extend(f"{index}-topshiriq: {error}" for error in _task_errors(task))
    for index, question in enumerate(questions, 1):
        errors.extend(f"{index}-savol: {error}" for error in _model_errors(question))
        if question.quiz_id:
            errors.append(f"{index}-savol dars testiga ham biriktirilgan.")
        if not strip_tags(question.text or "").strip() or not question.points:
            errors.append(f"{index}-savolda matn va ball bo‘lishi kerak.")
        if question.max_word_count and question.min_word_count > question.max_word_count:
            errors.append(f"{index}-savolda minimal so‘z soni maksimal qiymatdan oshgan.")
        choices = list(question.choices.all())
        for choice in choices:
            errors.extend(f"{index}-savol varianti: {error}" for error in _model_errors(choice))
        if choices or section.section_type == "grammar_quiz":
            if len({choice.text.strip() for choice in choices if choice.text.strip()}) != len(choices) or len(choices) < 2:
                errors.append(f"{index}-savolda kamida ikkita farqli variant kerak.")
            if sum(choice.is_correct for choice in choices) != 1:
                errors.append(f"{index}-savolda bitta to‘g‘ri variantni belgilang.")
            if section.section_type in {"speaking", "writing"}:
                errors.append(f"{index}-savolda og‘zaki yoki yozma javob kutiladi.")
    if section.section_type in {"reading", "listening", "grammar_quiz"}:
        points = sum(q.points for q in questions) + sum(item.points for task in tasks for item in task.items.all())
        if points and points != section.max_score:
            errors.append(f"Savollar jami {points} ball, bo‘lim maksimal bali {section.max_score}.")
    return errors


def exam_readiness_errors(exam, *, request=None):
    errors = _model_errors(exam)
    if exam.weight_percentage > 100 or exam.passing_score > 100 or not exam.max_attempts:
        errors.append("Ulush va o‘tish bali 100% dan oshmasin, urinishlar soni kamida 1 bo‘lsin.")
    prerequisite_id = exam.prerequisite_exam_id
    if prerequisite_id:
        prerequisites = dict(Exam.objects.published().filter(course=exam.course_id).values_list("pk", "prerequisite_exam_id"))
        seen = {exam.pk}
        while prerequisite_id:
            if prerequisite_id in seen:
                errors.append("Imtihonlarning oldindan topshirish shartlari aylanma bog‘langan.")
                break
            if prerequisite_id not in prerequisites:
                errors.append("Oldin topshiriladigan imtihon shu kursda nashr etilgan bo‘lishi kerak.")
                break
            seen.add(prerequisite_id)
            prerequisite_id = prerequisites[prerequisite_id]
    sections = list(exam.sections.prefetch_related(
        "questions__choices", "reading_passages", "reading_tasks__shared_options",
        "reading_tasks__items__options", "reading_tasks__items__accepted_answers",
    ).order_by("order", "pk"))
    if not sections:
        errors.append("Imtihonga kamida bitta bo‘lim qo‘shing.")
    for index, section in enumerate(sections, 1):
        errors.extend(f"{index}-bo‘lim: {error}" for error in _section_errors(section, request))
    return errors
