from django.core.management.base import BaseCommand, CommandError

from bot.miniapp_security import purge_expired_launches


class Command(BaseCommand):
    help = "Telegram Mini App’ning muddati o‘tgan tasdiqlarini cheklangan hajmda o‘chiradi."

    def add_arguments(self, parser):
        parser.add_argument("--batch-size", type=int, default=500)

    def handle(self, *args, **options):
        count = options["batch_size"]
        if not 1 <= count <= 5000:
            raise CommandError("batch-size 1–5000 oralig‘ida bo‘lishi kerak.")
        self.stdout.write(f"O‘chirilgan tasdiqlar: {purge_expired_launches(limit=count)}")
