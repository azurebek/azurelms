from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver
from django.db import transaction
from django.conf import settings
from cohorts.models import Cohort, Enrollment
from courses.models import Course, Lesson
from .policy import sync_course_rooms
from contextlib import contextmanager
import threading
import sys

from .access import sync_student_chat_access
from .models import ChatRoom


@contextmanager
def suppress_ai_signal():
    """Compatibility for old fixtures. Message inserts have no task side effect."""
    yield


# ==========================================
# 1. GURUH YARATILGANDA - AVTOMATIK GURUH CHATI OCHISH
# ==========================================
@receiver(post_save, sender=Course)
def update_instructor(sender, instance, created, raw=False, update_fields=None, **kwargs):
    if not created and not raw and (update_fields is None or {"instructor", "instructor_id"} & set(update_fields)):
        sync_course_rooms(instance.pk)


@receiver(post_save, sender=Cohort)
def create_cohort_group_chat(sender, instance, created, **kwargs):
    if created:
        ChatRoom.objects.get_or_create(
            room_type='group',
            name=f"{instance.name} - Muloqot Guruhi",
            cohort=instance
        )


# ==========================================
# 2. O'QUVCHI GURUHGA QO'SHILGANDA - UNI CHATLARGA ULASH
# ==========================================
@receiver(post_save, sender=Enrollment)
def setup_student_chats(sender, instance, created, **kwargs):
    sync_student_chat_access(instance.student)


@receiver(post_delete, sender=Enrollment)
def teardown_student_chats(sender, instance, **kwargs):
    sync_student_chat_access(instance.student)


# ==========================================
# Message creation never starts provider work implicitly.
@receiver(post_save, sender=Lesson)
def reindex_lesson_chunks(sender, instance, **kwargs):
    from .tasks import reindex_lesson_rag

    if not getattr(settings, "GEMINI_API_KEY", None):
        return

    def _dispatch():
        try:
            reindex_lesson_rag.delay(lesson_id=instance.id)
        except Exception as e:
            print(f"Celery dispatch error for lesson reindex. Falling back to local execution: {e}")
            if "test" in sys.argv:
                reindex_lesson_rag.run(lesson_id=instance.id)
                return
            threading.Thread(
                target=reindex_lesson_rag.run,
                kwargs={"lesson_id": instance.id},
                daemon=True,
            ).start()

    transaction.on_commit(_dispatch)
