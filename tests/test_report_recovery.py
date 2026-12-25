"""Testes de recuperação controlada de erros operacionais em laudos."""
import os
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agrointel import database
from agrointel.services import (
    ensure_default_organization, create_sample, create_laboratory, create_report,
    link_report_sample, review_report_sample, add_lab_result, review_lab_result,
    close_report_review,
)


class ReportRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"AGROINTEL_DATA_DIR": self.tmp.name})
        self.env.start()
        database.initialize_database()
        self.org = ensure_default_organization()
        self.sample = create_sample(self.org, "REC-SAMPLE")
        self.lab = create_laboratory(self.org, "Laboratório fictício")
        self.report = create_report(self.org, "REC-REPORT", self.lab)

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_closed_report_can_only_be_reopened_with_responsible_and_reason(self):
        from agrointel.services import reopen_report_review
        link_report_sample(self.org, self.report, self.sample, "A-01")
        review_report_sample(self.org, self.report, self.sample, True, "Responsável fictício")
        result = add_lab_result(self.org, self.report, self.sample, "pH", "5,1")
        review_lab_result(self.org, result, "accepted", reviewer_label="Responsável fictício")
        close_report_review(self.org, self.report, True, "Conferência inicial", reviewer_label="Responsável fictício")

        with self.assertRaises(ValueError):
            reopen_report_review(self.org, self.report, "", "Corrigir vínculo")
        with self.assertRaises(ValueError):
            reopen_report_review(self.org, self.report, "Responsável", "")
        reopen_report_review(self.org, self.report, "Responsável fictício", "Revisão necessária")

        with database.transaction() as db:
            report = db.execute("SELECT status,reviewed_at FROM reports WHERE id=?", (self.report,)).fetchone()
            event = db.execute(
                "SELECT action,reason,actor_label FROM audit_events WHERE entity_type='report' AND entity_id=? ORDER BY occurred_at DESC,rowid DESC LIMIT 1",
                (self.report,),
            ).fetchone()
        self.assertEqual(report["status"], "pending_review")
        self.assertIsNone(report["reviewed_at"])
        self.assertEqual(event["action"], "reopened")
        self.assertEqual(event["actor_label"], "Responsável fictício")
        self.assertIn("Revisão necessária", event["reason"])

    def test_rejected_sample_link_can_be_reopened_with_reason_and_history(self):
        from agrointel.services import reopen_report_sample_link
        link_report_sample(self.org, self.report, self.sample, "A-01")
        review_report_sample(self.org, self.report, self.sample, False, "Responsável fictício")
        reopen_report_sample_link(
            self.org, self.report, self.sample, "Responsável fictício", "Código do laboratório conferido novamente"
        )
        with database.transaction() as db:
            link = db.execute(
                "SELECT link_status FROM report_samples WHERE report_id=? AND sample_id=?",
                (self.report, self.sample),
            ).fetchone()
            event = db.execute(
                "SELECT action,reason,actor_label FROM audit_events WHERE entity_type='report_sample' AND entity_id=? ORDER BY occurred_at DESC,rowid DESC LIMIT 1",
                (self.report,),
            ).fetchone()
        self.assertEqual(link["link_status"], "pending")
        self.assertEqual(event["action"], "reopened")
        self.assertEqual(event["actor_label"], "Responsável fictício")
        self.assertIn("Código do laboratório conferido novamente", event["reason"])

    def test_same_laboratory_sample_label_cannot_map_to_two_internal_samples(self):
        second_sample = create_sample(self.org, "REC-SAMPLE-02")
        link_report_sample(self.org, self.report, self.sample, "A-01")
        with self.assertRaises(ValueError):
            link_report_sample(self.org, self.report, second_sample, " a-01 ")

    def test_report_cannot_be_accepted_without_any_active_result(self):
        link_report_sample(self.org, self.report, self.sample, "A-01")
        review_report_sample(self.org, self.report, self.sample, True, "Responsável fictício")
        with self.assertRaises(ValueError):
            close_report_review(self.org, self.report, True, "Sem resultados")

    def test_rejected_link_cannot_be_reopened_after_report_is_closed(self):
        from agrointel.services import reopen_report_sample_link
        link_report_sample(self.org, self.report, self.sample, "A-01")
        review_report_sample(self.org, self.report, self.sample, False, "Responsável fictício")
        close_report_review(self.org, self.report, False, "Laudo rejeitado", reviewer_label="Responsável fictício")
        with self.assertRaises(ValueError):
            reopen_report_sample_link(
                self.org, self.report, self.sample, "Responsável fictício", "Rever vínculo"
            )


if __name__ == "__main__":
    unittest.main()
