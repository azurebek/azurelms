"""Fence legacy inserts once the first verified writer generation has committed."""
from django.db import migrations


def install(apps, schema_editor):
    message = apps.get_model("messenger", "Message")._meta.db_table
    gate = apps.get_model("messenger", "MessengerCutoverReceipt")._meta.db_table
    receipt = apps.get_model("messenger", "ChatOperationReceipt")._meta.db_table
    invalid = f"""
        EXISTS (SELECT 1 FROM {gate} WHERE min_writer_epoch >= 1)
        AND (
            NEW.sequence IS NULL OR NEW.client_message_id IS NULL OR NEW.public_id IS NULL
            OR NEW.idempotency_origin <> 'client_supplied'
            OR NOT EXISTS (
                SELECT 1 FROM {receipt} r
                WHERE r.id=NEW.operation_receipt_id AND r.room_id=NEW.room_id
                AND r.status='accepted' AND r.result_id=NEW.public_id
                AND r.message_sequence=NEW.sequence AND r.client_message_id=NEW.client_message_id
                AND r.payload_hash=NEW.client_payload_hash
                AND (
                    (r.actor_kind='user' AND NEW.sender_id IS NOT NULL AND NOT NEW.is_ai_response
                     AND NEW.kind IN ('text', 'attachment'))
                    OR (r.actor_kind='ai_worker' AND NEW.sender_id IS NULL AND NEW.is_ai_response AND NEW.kind='ai')
                    OR (r.actor_kind='system' AND NEW.sender_id IS NULL AND NOT NEW.is_ai_response AND NEW.kind='system')
                )
            )
        )
    """
    if schema_editor.connection.vendor == "sqlite":
        schema_editor.execute(f"""
            CREATE TRIGGER messenger_require_receipt BEFORE INSERT ON {message}
            WHEN {invalid}
            BEGIN SELECT RAISE(ABORT, 'Messenger writer required'); END
        """)
    elif schema_editor.connection.vendor == "postgresql":
        schema_editor.execute(f"""
            CREATE FUNCTION messenger_require_receipt_fn() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                IF {invalid} THEN
                    RAISE EXCEPTION 'Messenger writer required' USING ERRCODE = '23514';
                END IF;
                RETURN NEW;
            END;
            $$
        """)
        schema_editor.execute(f"""
            CREATE TRIGGER messenger_require_receipt BEFORE INSERT ON {message}
            FOR EACH ROW EXECUTE FUNCTION messenger_require_receipt_fn()
        """)


def uninstall(apps, schema_editor):
    gate = apps.get_model("messenger", "MessengerCutoverReceipt")
    if gate.objects.using(schema_editor.connection.alias).filter(min_writer_epoch__gte=1).exists():
        raise RuntimeError("Active writer receipt. Roll back transport without downgrading the writer.")
    message = apps.get_model("messenger", "Message")._meta.db_table
    if schema_editor.connection.vendor == "sqlite":
        schema_editor.execute("DROP TRIGGER IF EXISTS messenger_require_receipt")
    elif schema_editor.connection.vendor == "postgresql":
        schema_editor.execute(f"DROP TRIGGER IF EXISTS messenger_require_receipt ON {message}")
        schema_editor.execute("DROP FUNCTION IF EXISTS messenger_require_receipt_fn()")


class Migration(migrations.Migration):
    dependencies = [("messenger", "0018_cutover_evidence")]
    operations = [migrations.RunPython(install, uninstall)]
