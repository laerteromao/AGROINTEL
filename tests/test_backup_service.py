"""Testes de backup e restauração integral do AGROINTEL."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agrointel import database
from agrointel.services import ensure_default_organization, create_report
from agrointel.document_storage import attach_report_document, read_report_document
from agrointel.backup_service import create_full_backup, restore_full_backup


class FullBackupTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"AGROINTEL_DATA_DIR": self.tmp.name})
        self.env.start()
        database.initialize_database()
        self.org = ensure_default_organization()
        self.report = create_report(self.org, "BACKUP-001")
        self.content = b"%PDF-1.7\\nbackup ficticio\\n"
        attach_report_document(self.org, self.report, "laudo.pdf", self.content)
        self.backup = Path(self.tmp.name) / "exports" / "agrointel.zip"

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_backup_contains_database_and_original_documents(self):
        result = create_full_backup(self.backup)
        self.assertEqual(result["files"], 2)
        self.assertTrue(self.backup.is_file())

    def test_restore_recovers_database_and_document(self):
        create_full_backup(self.backup)
        with database.transaction() as db:
            db.execute("DELETE FROM lab_results WHERE report_id=?", (self.report,))
            db.execute("DELETE FROM report_samples WHERE report_id=?", (self.report,))
            db.execute("DELETE FROM report_revisions WHERE report_id=?", (self.report,))
            db.execute("DELETE FROM reports WHERE id=?", (self.report,))
        doc = next((Path(self.tmp.name) / "documents" / "reports").glob("*.pdf"))
        doc.unlink()
        result = restore_full_backup(self.backup)
        self.assertEqual(result["schema_version"], 6)
        self.assertEqual(result["documents_restored"], 1)
        self.assertEqual(read_report_document(self.org, self.report), self.content)
        self.assertEqual(database.integrity_report()["integrity"], "ok")

    def test_corrupted_backup_is_rejected_without_changing_live_data(self):
        create_full_backup(self.backup)
        raw = bytearray(self.backup.read_bytes())
        raw[-20] ^= 0xFF
        self.backup.write_bytes(raw)
        with self.assertRaises(Exception):
            restore_full_backup(self.backup)
        self.assertEqual(read_report_document(self.org, self.report), self.content)

    def test_restore_rejects_missing_backup(self):
        with self.assertRaises(FileNotFoundError):
            restore_full_backup(Path(self.tmp.name) / "missing.zip")


if __name__ == "__main__":
    unittest.main()
