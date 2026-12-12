import json

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db.models import Q

from cohorts.models import enrollment_active_access_q
from messenger.policy import sync_academic, sync_course_rooms
from courses.models import Course


class Command(BaseCommand):
    help = "Reconcile current course/instructor assignments after reviewing membership differences."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true")
        parser.add_argument("--courses", action="store_true", help="Refresh instructors even in empty groups.")
        parser.add_argument("--after", type=int, default=0)
        parser.add_argument("--limit", type=int, default=100)

    def handle(self, *args, **options):
        after, limit = options["after"], options["limit"]
        if after < 0 or not 1 <= limit <= 5000:
            raise CommandError("Expected --after >= 0 and --limit 1..5000")
        if options["courses"]:
            courses = list(Course.objects.filter(pk__gt=after).order_by("pk").values_list("pk", flat=True)[:limit+1])
            for pk in courses[:limit]:
                if options["apply"]:
                    sync_course_rooms(pk)
                after = pk
            return json.dumps(dict(dry_run=not options["apply"], after=after, more=len(courses) > limit,
                                   courses=min(len(courses), limit)))
        learners = get_user_model().objects.filter(
            enrollment_active_access_q(prefix="enrollments__") | Q(chat_memberships__role="learner"),
            pk__gt=after, is_staff=False, is_superuser=False,
        ).distinct().order_by("pk")
        batch = list(learners[:limit+1])
        for student in batch[:limit]:
            if options["apply"]:
                sync_academic(student)
            after = student.pk
        return json.dumps(dict(dry_run=not options["apply"], after=after, more=len(batch) > limit,
                               learners=min(len(batch), limit)))
