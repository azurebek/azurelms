from django.core.management.base import BaseCommand, CommandError

from messenger.runtime import ready, verify_release, Incompatible


class Command(BaseCommand):
    help = "Verify the Messenger release after migrations without registering an instance."

    def handle(self, *args, **options):
        try:
            verify_release()
        except Incompatible as exc:
            raise CommandError(str(exc)) from None
        if not ready():
            raise CommandError("Messenger runtime incompatible")
        return "Messenger runtime compatible"
