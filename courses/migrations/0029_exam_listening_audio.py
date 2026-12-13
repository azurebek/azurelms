from django.db import migrations, models

import core.private_storage
import courses.models


def protect_audio_on_rollback(apps, schema_editor):
    ExamSection = apps.get_model("courses", "ExamSection")
    if ExamSection.objects.using(schema_editor.connection.alias).exclude(listening_audio="").exists():
        raise RuntimeError("Exam audio references must be preserved. Use a forward repair.")


class Migration(migrations.Migration):
    dependencies = [("courses", "0028_exam_authoring_lifecycle")]

    operations = [
        migrations.AddField(
            model_name="examsection",
            name="listening_audio",
            field=models.FileField(
                blank=True, editable=False, storage=core.private_storage.private_media_storage,
                upload_to=courses.models.exam_listening_audio_path, verbose_name="Imtihon audiosi",
            ),
        ),
        migrations.RunPython(migrations.RunPython.noop, protect_audio_on_rollback),
    ]
