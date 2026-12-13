from django.apps import AppConfig


class SitConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "sit"
    verbose_name = "SIT — Study in Turkey"

    def ready(self):
        from . import signals  # noqa: F401
