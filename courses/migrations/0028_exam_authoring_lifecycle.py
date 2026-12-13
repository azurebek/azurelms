from django.db import migrations, models


def protect_drafts_on_rollback(apps, schema_editor):
    Exam = apps.get_model("courses", "Exam")
    if Exam.objects.using(schema_editor.connection.alias).filter(publication_status="draft").exists():
        raise RuntimeError("Draft exams must stay private. Use a draft-aware code rollback or forward repair.")


class Migration(migrations.Migration):
    dependencies = [("courses", "0027_certificate_public_verifier")]

    operations = [
        # Existing exams were all visible. Keep their content, IDs and results.
        migrations.AddField(
            model_name="exam",
            name="publication_status",
            field=models.CharField(max_length=12, default="published", editable=False),
            preserve_default=False,
        ),
        migrations.AlterField(
            model_name="exam",
            name="publication_status",
            field=models.CharField(
                max_length=12, default="draft", editable=False,
                choices=[("draft", "Qoralama"), ("published", "Nashr etilgan")],
            ),
        ),
        migrations.AddField(
            model_name="exam",
            name="published_at",
            field=models.DateTimeField(blank=True, null=True, editable=False),
        ),
        migrations.AddField(
            model_name="exam",
            name="authoring_revision",
            field=models.PositiveBigIntegerField(default=0, editable=False),
        ),
        migrations.RunPython(migrations.RunPython.noop, protect_drafts_on_rollback),
    ]
