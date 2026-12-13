from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.dateparse import parse_datetime

from .models import BlogPost, BlogPostVersion


CONTENT_FIELDS = (
    "title", "cover_alt_text", "excerpt", "featured_quote", "body",
    "featured", "allow_comments", "seo_title", "meta_description",
)


class StaleDraft(ValidationError):
    pass


def _snapshot(post, *, tag_names=None):
    return {
        **{name: getattr(post, name) for name in CONTENT_FIELDS},
        "cover_image": post.cover_image.name or "",
        "tag_names": sorted(post.tags.values_list("name", flat=True)) if tag_names is None else tag_names,
        "status": post.status,
        "published_at": post.published_at.isoformat() if post.published_at else None,
    }


def working_copy(post):
    if post.working_draft:
        for name in (*CONTENT_FIELDS, "cover_image", "status"):
            setattr(post, name, post.working_draft[name])
        scheduled = post.working_draft["published_at"]
        post.published_at = parse_datetime(scheduled) if scheduled else None
    return post


def _locked_post(*, actor, post_id, expected_revision):
    posts = BlogPost.objects.select_for_update()
    if not actor.is_superuser:
        posts = posts.filter(author=actor)
    post = posts.get(pk=post_id)
    if post.edit_revision != expected_revision:
        raise StaleDraft("Maqola boshqa oynada o‘zgargan. Yangi holatini ochib, qayta tahrirlang.")
    return post


def _record(post, actor, event, snapshot):
    return BlogPostVersion.objects.create(
        post=post, actor=actor, event=event, snapshot=snapshot, number=post.edit_revision,
    )


def _baseline(post):
    if post.edit_revision == 0:
        _record(post, None, BlogPostVersion.Event.BASELINE, _snapshot(post))


@transaction.atomic
def save_editorial_form(*, actor, form, stage_draft=False):
    """Save one editor command under the post lock, including its history."""
    if not actor.is_active or not (actor.is_staff or actor.is_superuser):
        raise PermissionError
    proposed = form.save(commit=False)
    current = None
    if proposed.pk:
        current = _locked_post(
            actor=actor, post_id=proposed.pk, expected_revision=form.cleaned_data["edit_revision"],
        )

    if current and stage_draft:
        proposed._meta.get_field("cover_image").pre_save(proposed, add=False)
        snapshot = _snapshot(proposed, tag_names=form.cleaned_tag_names())
        if current.working_draft == snapshot:
            return current
        _baseline(current)
        current.working_draft = snapshot
        current.edit_revision += 1
        current.save(update_fields=["working_draft", "edit_revision"])
        _record(current, actor, BlogPostVersion.Event.DRAFT, snapshot)
        return current

    previous_status = current.status if current else BlogPost.STATUS_DRAFT
    if current:
        if (not current.working_draft and proposed.cover_image._committed
                and _snapshot(proposed, tag_names=form.cleaned_tag_names()) == _snapshot(current)):
            return current
        _baseline(current)
        for field in (*CONTENT_FIELDS, "cover_image", "status", "published_at"):
            setattr(current, field, getattr(proposed, field))
        current.edit_revision += 1
        current.working_draft = None
        current.save(update_fields=[
            *CONTENT_FIELDS, "cover_image", "status", "published_at", "reading_time_minutes",
            "edit_revision", "working_draft", "updated_at",
        ])
        proposed = current
    else:
        proposed.author = actor
        proposed.edit_revision = 1
        proposed.save()
    form.instance = proposed
    form.save_m2m()

    if proposed.status == BlogPost.STATUS_PUBLISHED:
        event = BlogPostVersion.Event.PUBLISHED if proposed.is_live else BlogPostVersion.Event.SCHEDULED
    elif previous_status == BlogPost.STATUS_PUBLISHED:
        event = BlogPostVersion.Event.UNPUBLISHED
    else:
        event = BlogPostVersion.Event.DRAFT
    _record(proposed, actor, event, _snapshot(proposed))
    return proposed


@transaction.atomic
def restore_version(*, actor, post_id, expected_revision, version_number):
    if not actor.is_active or not (actor.is_staff or actor.is_superuser):
        raise PermissionError
    post = _locked_post(actor=actor, post_id=post_id, expected_revision=expected_revision)
    version = post.versions.get(number=version_number)
    snapshot = {**version.snapshot, "status": BlogPost.STATUS_DRAFT, "published_at": None}
    if post.working_draft == snapshot:
        return
    post.working_draft = snapshot
    post.edit_revision += 1
    post.save(update_fields=["working_draft", "edit_revision"])
    _record(post, actor, BlogPostVersion.Event.RESTORED, snapshot)
