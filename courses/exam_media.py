"""V1 listening source policy: no external hosts, remote fetch or CSP widening."""
from urllib.parse import urljoin, urlsplit
from django.urls import reverse


def section_audio_source(section):
    if section.section_type == "listening" and section.listening_audio:
        return reverse("exam_listening_audio", args=[section.exam.course_id, section.exam_id, section.pk])
    return section.media_url or ""


def diagram_image_url(task):
    if task.diagram_image and task.task_type == "diagram_label":
        return reverse("exam_diagram_image", args=[task.section.exam.course_id, task.section.exam_id, task.pk])
    return ""


def listening_media_url(section, request):
    value = section_audio_source(section)
    if section.section_type != 'listening' or not value or any(ord(c) <= 32 or c == '\\' for c in value):
        return ''
    try:
        base = urlsplit(request.build_absolute_uri('/'))
        source = urlsplit(urljoin(base.geturl(), value))
        def origin(url):
            return url.scheme.lower(), url.hostname, url.port or (443 if url.scheme == 'https' else 80)
        if source.scheme not in ('http', 'https') or source.username is not None or source.password is not None:
            return ''
        if origin(source) != origin(base):
            return ''
        return source.geturl()
    except ValueError:
        return ''
