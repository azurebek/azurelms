from django.db import migrations, models

import core.private_storage
import courses.models


def protect_diagrams_on_rollback(apps, schema_editor):
    ReadingTask = apps.get_model("courses", "ReadingTask")
    if ReadingTask.objects.using(schema_editor.connection.alias).exclude(diagram_image="").exists():
        raise RuntimeError("Exam diagram references must be preserved. Use a forward repair.")


class Migration(migrations.Migration):
    dependencies = [("courses", "0029_exam_listening_audio")]

    operations = [
        migrations.AddField(
            model_name="readingtask",
            name="diagram_image",
            field=models.FileField(
                blank=True, editable=False, storage=core.private_storage.private_media_storage,
                upload_to=courses.models.exam_diagram_image_path, verbose_name="Imtihon diagrammasi",
            ),
        ),
        migrations.AddField(
            model_name="readingtask",
            name="diagram_alt",
            field=models.CharField(blank=True, max_length=255, verbose_name="Diagramma tavsifi"),
        ),
        migrations.RunPython(migrations.RunPython.noop, protect_diagrams_on_rollback),
    ]
