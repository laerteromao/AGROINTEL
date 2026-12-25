import os
import tempfile
import unittest
from pathlib import Path

sys_path = str(Path(__file__).resolve().parents[1] / "src")
import sys
sys.path.insert(0, sys_path)

from agrointel.database import initialize_database, transaction
from agrointel.services import (
    ensure_default_organization, create_sample, create_report, create_laboratory,
    link_report_sample, review_report_sample, add_lab_result,
)
from agrointel.document_storage import attach_report_document, attach_report_revision


class SecondAuditRegressionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["AGROINTEL_DATA_DIR"] = self.tmp.name
        initialize_database()
        self.org = ensure_default_organization()

    def tearDown(self):
        os.environ.pop("AGROINTEL_DATA_DIR", None)
        self.tmp.cleanup()

    def _report_with_confirmed_sample(self, code="R-ADMIN"):
        sample = create_sample(self.org, "S-" + code)
        laboratory = create_laboratory(self.org, "Laboratório fictício")
        report = create_report(self.org, code, laboratory)
        attach_report_document(self.org, report, "original.pdf", b"%PDF-1.4\noriginal")
        link_report_sample(self.org, report, sample, "PONTO 01")
        review_report_sample(self.org, report, sample, True, "Operador fictício")
        return report, sample

    def test_administrative_document_correction_keeps_confirmed_sample_link_current(self):
        report, sample = self._report_with_confirmed_sample()
        attach_report_revision(
            self.org, report, "corrigido.pdf", b"%PDF-1.4\nadministrative",
            "administrative_correction", "Correção administrativa do documento",
        )

        with transaction() as db:
            current = db.execute(
                "SELECT id FROM report_revisions WHERE report_id=? AND is_current=1",
                (report,),
            ).fetchone()["id"]
            link = db.execute(
                "SELECT report_revision_id,link_status FROM report_samples WHERE report_id=? AND sample_id=?",
                (report, sample),
            ).fetchone()

        self.assertEqual(link["report_revision_id"], current)
        self.assertEqual(link["link_status"], "confirmed")
        result_id = add_lab_result(
            self.org, report, sample, "Parâmetro fictício", "1,25", "unidade fictícia"
        )
        self.assertTrue(result_id)


    def test_superseded_results_do_not_block_rejecting_new_revision_link(self):
        report, sample = self._report_with_confirmed_sample("R-OFFICIAL")
        attach_report_revision(
            self.org, report, "retificado.pdf", b"%PDF-1.4\\nofficial",
            "official_correction", "Retificação oficial", "Operador fictício",
        )
        link_report_sample(self.org, report, sample, "PONTO 01")
        review_report_sample(self.org, report, sample, True, "Operador fictício")
        add_lab_result(self.org, report, sample, "Parâmetro fictício", "2,50", "unidade fictícia")

        review_report_sample(self.org, report, sample, False, "Operador fictício")

        with transaction() as db:
            status = db.execute(
                "SELECT link_status FROM report_samples WHERE report_id=? AND sample_id=?",
                (report, sample),
            ).fetchone()["link_status"]
        self.assertEqual(status, "rejected")


if __name__ == "__main__":
    unittest.main()
