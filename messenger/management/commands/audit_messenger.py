import json

from django.core.management.base import BaseCommand

from messenger.integrity import audit_messenger


class Command(BaseCommand):
    help = "Read-only Messenger integrity and message ordering rehearsal"

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Read-only, also the default.")
        parser.add_argument("--json-output", action="store_true")

    def handle(self, *args, **options):
        report = audit_messenger()
        return json.dumps(report, sort_keys=True, indent=None if options["json_output"] else 2)
