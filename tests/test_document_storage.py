"""Testes do armazenamento privado de documentos de laudos."""
import hashlib
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agrointel import database
from agrointel.services import ensure_default_organization, create_report
from agrointel.document_storage import attach_report_document, read_report_document, attach_report_revision, read_report_revision_document, MAX_DOCUMENT_BYTES


class ReportDocumentStorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"AGROINTEL_DATA_DIR": self.tmp.name})
        self.env.start()
        database.initialize_database()
        self.org = ensure_default_organization()
        self.report = create_report(self.org, "DOC-001")

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_pdf_is_stored_with_backend_hash_and_readable(self):
        content = b"%PDF-1.7\\nconteudo ficticio\\n"
        result = attach_report_document(self.org, self.report, "../../laudo teste.pdf", content)
        self.assertEqual(result["sha256"], hashlib.sha256(content).hexdigest())
        self.assertEqual(result["mime_type"], "application/pdf")
        self.assertEqual(read_report_document(self.org, self.report), content)
        self.assertNotIn("/", result["filename"])
        with database.transaction() as db:
            row = db.execute("SELECT document_storage_key,document_size_bytes FROM reports WHERE id=?", (self.report,)).fetchone()
        self.assertEqual(row["document_size_bytes"], len(content))
        self.assertTrue((Path(self.tmp.name) / "documents" / "reports" / row["document_storage_key"]).is_file())

    def test_rejects_invalid_signature(self):
        with self.assertRaises(ValueError):
            attach_report_document(self.org, self.report, "bad.pdf", b"not a pdf")
        with database.transaction() as db:
            self.assertIsNone(db.execute("SELECT document_storage_key FROM reports WHERE id=?", (self.report,)).fetchone()[0])

    def test_rejects_oversized_file(self):
        with self.assertRaises(ValueError):
            attach_report_document(self.org, self.report, "large.pdf", b"%PDF-" + b"x" * MAX_DOCUMENT_BYTES)

    def test_does_not_overwrite_existing_document(self):
        attach_report_document(self.org, self.report, "one.pdf", b"%PDF-1.7\\none")
        with self.assertRaises(ValueError):
            attach_report_document(self.org, self.report, "two.pdf", b"%PDF-1.7\\ntwo")
        self.assertEqual(read_report_document(self.org, self.report), b"%PDF-1.7\\none")

    def test_document_is_scoped_to_organization(self):
        attach_report_document(self.org, self.report, "one.pdf", b"%PDF-1.7\\none")
        with self.assertRaises(FileNotFoundError):
            read_report_document("other-org", self.report)


    def test_official_correction_preserves_original_and_advances_current_version(self):
        original=b"%PDF-1.7\\noriginal"
        corrected=b"%PDF-1.7\\nretificado"
        attach_report_document(self.org,self.report,"original.pdf",original)
        first=attach_report_revision(self.org,self.report,"retificado.pdf",corrected,"official_correction","Retificação emitida pelo laboratório","RT fictício")
        self.assertEqual(first["version_number"],2)
        self.assertEqual(read_report_revision_document(self.org,first["revision_id"]),corrected)
        with database.transaction() as db:
            rows=db.execute("SELECT version_number,is_current,revision_kind FROM report_revisions WHERE report_id=? ORDER BY version_number",(self.report,)).fetchall()
            self.assertEqual([(r["version_number"],r["is_current"]) for r in rows],[(1,0),(2,1)])
            self.assertEqual(rows[0]["revision_kind"],"original")
        self.assertEqual(read_report_document(self.org,self.report),corrected)
        self.assertEqual(len(list((Path(self.tmp.name)/"documents"/"reports").glob("*.pdf"))),2)

    def test_revision_requires_reason_and_valid_document(self):
        with self.assertRaises(ValueError):
            attach_report_revision(self.org,self.report,"retificado.pdf",b"%PDF-1.7\\nx","official_correction"," ")
        with self.assertRaises(ValueError):
            attach_report_revision(self.org,self.report,"retificado.pdf",b"invalid","official_correction","Motivo")
        with database.transaction() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM report_revisions WHERE report_id=?",(self.report,)).fetchone()[0],1)

    def test_administrative_correction_is_not_official_retification(self):
        result=attach_report_revision(self.org,self.report,"ajuste.pdf",b"%PDF-1.7\\nmanual","administrative_correction","Correção de metadado")
        with database.transaction() as db:
            row=db.execute("SELECT revision_kind FROM report_revisions WHERE id=?",(result["revision_id"],)).fetchone()
        self.assertEqual(row["revision_kind"],"administrative_correction")

    def test_revision_document_is_scoped_to_organization(self):
        result=attach_report_revision(self.org,self.report,"retificado.pdf",b"%PDF-1.7\\nx","official_correction","Motivo","Responsável fictício")
        with self.assertRaises(FileNotFoundError):
            read_report_revision_document("other-org",result["revision_id"])


    def test_official_retification_reopens_report_and_supersedes_previous_cycle(self):
        from agrointel.services import (
            create_laboratory, create_sample, link_report_sample, review_report_sample,
            add_lab_result, review_lab_result, close_report_review,
        )
        sample = create_sample(self.org, "RET-SAMPLE-01")
        laboratory = create_laboratory(self.org, "Laboratório fictício")
        report = create_report(self.org, "RET-REPORT-01", laboratory)
        attach_report_document(self.org, report, "original.pdf", b"%PDF-1.7\\noriginal")
        link_report_sample(self.org, report, sample, "PONTO 01")
        review_report_sample(self.org, report, sample, True, "Responsável fictício")
        old_result = add_lab_result(self.org, report, sample, "pH", "5,2")
        review_lab_result(self.org, old_result, "accepted", reviewer_label="Responsável fictício")
        close_report_review(self.org, report, True, "Conferência inicial", reviewer_label="Responsável fictício")

        revision = attach_report_revision(
            self.org, report, "retificado.pdf", b"%PDF-1.7\\nretificado",
            "official_correction", "Valor corrigido pelo laboratório", "Responsável fictício",
        )
        with database.transaction() as db:
            report_row = db.execute("SELECT status FROM reports WHERE id=?", (report,)).fetchone()
            old_row = db.execute("SELECT record_status FROM lab_results WHERE id=?", (old_result,)).fetchone()
            active_links = db.execute("SELECT COUNT(*) FROM report_samples WHERE report_id=?", (report,)).fetchone()[0]
            history = db.execute(
                "SELECT record_status,report_revision_id FROM report_sample_link_history WHERE report_id=?",
                (report,),
            ).fetchone()
        self.assertEqual(report_row["status"], "pending_review")
        self.assertEqual(old_row["record_status"], "superseded")
        self.assertEqual(active_links, 0)
        self.assertEqual(history["record_status"], "superseded")
        self.assertNotEqual(history["report_revision_id"], revision["revision_id"])
        with database.transaction() as db:
            with self.assertRaises(Exception):
                db.execute("DELETE FROM report_sample_link_history WHERE report_id=?", (report,))
        from agrointel.services import create_lab_result_catalog_link, create_lab_result_normalization
        with self.assertRaises(ValueError):
            create_lab_result_catalog_link(self.org, old_result, "compatibilidade-inexistente", "teste")
        with self.assertRaises(ValueError):
            create_lab_result_normalization(self.org, old_result, "vinculo-inexistente", "teste")

        link_report_sample(self.org, report, sample, "PONTO 01")
        review_report_sample(self.org, report, sample, True, "Responsável fictício")
        new_result = add_lab_result(self.org, report, sample, "pH", "5,6")
        with database.transaction() as db:
            new_row = db.execute(
                "SELECT report_revision_id,record_status FROM lab_results WHERE id=?", (new_result,)
            ).fetchone()
        self.assertEqual(new_row["report_revision_id"], revision["revision_id"])
        self.assertEqual(new_row["record_status"], "active")
        self.assertEqual(
            read_report_document(self.org, report), b"%PDF-1.7\\nretificado"
        )

    def test_official_retification_requires_responsible_name(self):
        with self.assertRaises(ValueError):
            attach_report_revision(
                self.org, self.report, "retificado.pdf", b"%PDF-1.7\\nx",
                "official_correction", "Motivo informado", "",
            )


if __name__ == "__main__":
    unittest.main()
