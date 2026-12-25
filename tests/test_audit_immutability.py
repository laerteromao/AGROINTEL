"""Proteção dos valores originais e da trilha de auditoria."""
import json
import os
import tempfile
import unittest
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agrointel import database
from agrointel.services import (
    ensure_default_organization, create_sample, create_laboratory, create_report,
    link_report_sample, review_report_sample, add_lab_result, review_lab_result,
)


class AuditImmutabilityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"AGROINTEL_DATA_DIR": self.tmp.name})
        self.env.start()
        database.initialize_database()
        self.org = ensure_default_organization()
        self.sample = create_sample(self.org, "AUDIT-SAMPLE")
        self.lab = create_laboratory(self.org, "Laboratório fictício")
        self.report = create_report(self.org, "AUDIT-REPORT", self.lab)
        link_report_sample(self.org, self.report, self.sample, "AUD-01")
        review_report_sample(self.org, self.report, self.sample, True, "Responsável fictício")
        self.result = add_lab_result(self.org, self.report, self.sample, "pH", "5,2")

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_review_records_actor_and_before_after_and_original_is_immutable(self):
        reviewer = "Responsável fictício"
        review_lab_result(
            self.org, self.result, "accepted", reviewer_label=reviewer, notes="Conferido"
        )
        with database.transaction() as db:
            event = db.execute(
                """SELECT actor_label,before_json,after_json FROM audit_events
                   WHERE entity_type='lab_result' AND entity_id=? AND action='reviewed'
                   ORDER BY rowid DESC LIMIT 1""",
                (self.result,),
            ).fetchone()
        self.assertEqual(event["actor_label"], reviewer)
        before = json.loads(event["before_json"])
        after = json.loads(event["after_json"])
        self.assertEqual(before["quality_status"], "unreviewed")
        self.assertEqual(after["quality_status"], "accepted")
        self.assertEqual(before["original_value_text"], "5,2")
        self.assertEqual(after["original_value_text"], "5,2")

        with database.transaction() as db:
            with self.assertRaises(Exception):
                db.execute(
                    "UPDATE lab_results SET original_value_text='99' WHERE id=?",
                    (self.result,),
                )
            with self.assertRaises(Exception):
                db.execute("DELETE FROM lab_results WHERE id=?", (self.result,))

    def test_audit_events_cannot_be_updated_or_deleted(self):
        with database.transaction() as db:
            event_id = db.execute(
                "SELECT id FROM audit_events WHERE entity_type='lab_result' AND entity_id=? ORDER BY rowid DESC LIMIT 1",
                (self.result,),
            ).fetchone()["id"]
            with self.assertRaises(Exception):
                db.execute("UPDATE audit_events SET reason='apagado' WHERE id=?", (event_id,))
            with self.assertRaises(Exception):
                db.execute("DELETE FROM audit_events WHERE id=?", (event_id,))


if __name__ == "__main__":
    unittest.main()
