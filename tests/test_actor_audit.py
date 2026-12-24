"""Testes de autoria autenticada e imutabilidade da auditoria operacional."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agrointel.database import initialize_database, transaction, set_current_actor
from agrointel.auth import create_initial_admin
from agrointel.services import ensure_default_organization, create_property, create_report, create_sample, list_operational_audit_events
from agrointel.document_storage import attach_report_document


class ActorAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="agrointel-actor-audit-")
        self.env = patch.dict(os.environ, {"AGROINTEL_DATA_DIR": self.temp.name})
        self.env.start()
        initialize_database()
        self.admin_id = create_initial_admin(
            "audit.admin", "Administrador auditado",
            "AuditAdmin2026!Safe", "AuditAdmin2026!Safe",
        )
        self.org = ensure_default_organization()

    def tearDown(self):
        set_current_actor(None)
        self.env.stop()
        self.temp.cleanup()

    def test_business_and_document_events_capture_authenticated_actor(self):
        set_current_actor(self.admin_id)
        property_id = create_property(self.org, "Propriedade auditada")
        report_id = create_report(self.org, "AUDIT-REPORT")
        attach_report_document(self.org, report_id, "original.pdf", b"%PDF-1.7\\noriginal")
        with transaction() as db:
            rows = db.execute(
                "SELECT entity_type,action,actor_user_id FROM audit_events WHERE actor_user_id=?",
                (self.admin_id,),
            ).fetchall()
        events = {(row["entity_type"], row["action"]) for row in rows}
        self.assertIn(("property", "created"), events)
        self.assertIn(("report", "created"), events)
        self.assertIn(("report", "document_attached"), events)
        self.assertTrue(all(row["actor_user_id"] == self.admin_id for row in rows))
        visible = list_operational_audit_events(self.org, 100)
        self.assertTrue(any(x["actor_user_id"] == self.admin_id and x["action"] == "document_attached" for x in visible))

    def test_unattributed_legacy_style_events_remain_nullable(self):
        set_current_actor(None)
        create_sample(self.org, "S-UNATTRIBUTED")
        with transaction() as db:
            row = db.execute(
                "SELECT actor_user_id FROM audit_events WHERE entity_type='sample' ORDER BY occurred_at DESC LIMIT 1"
            ).fetchone()
        self.assertIsNone(row["actor_user_id"])

    def test_inactive_actor_cannot_create_operational_audit_events(self):
        from agrointel.auth import create_user, set_user_status
        assistant_id = create_user(
            self.admin_id, "audit.assistant", "Auxiliar auditado",
            "AuditAssistant2026!Safe", "field_assistant",
        )
        set_current_actor(assistant_id)
        set_user_status(self.admin_id, assistant_id, False)
        with self.assertRaises(Exception):
            create_property(self.org, "Não deve ser gravada")
        with transaction() as db:
            row = db.execute(
                "SELECT COUNT(*) FROM properties WHERE name='Não deve ser gravada'"
            ).fetchone()
        self.assertEqual(row[0], 0)

    def test_operational_audit_events_are_append_only(self):
        set_current_actor(self.admin_id)
        create_property(self.org, "Imutabilidade")
        with transaction() as db:
            event_id = db.execute(
                "SELECT id FROM audit_events WHERE entity_type='property' ORDER BY occurred_at DESC LIMIT 1"
            ).fetchone()["id"]
            with self.assertRaises(Exception):
                db.execute("UPDATE audit_events SET action='tampered' WHERE id=?", (event_id,))
            with self.assertRaises(Exception):
                db.execute("DELETE FROM audit_events WHERE id=?", (event_id,))


if __name__ == "__main__":
    unittest.main()
