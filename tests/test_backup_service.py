"""Testes de backup e restauração integral do AGROINTEL."""
import os
import tempfile
import unittest
import json
import zipfile
from pathlib import Path
from unittest.mock import patch
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agrointel import database
from agrointel.services import ensure_default_organization, create_report
from agrointel.document_storage import attach_report_document, read_report_document
from agrointel.backup_service import create_full_backup, restore_full_backup, _validate_archive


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
            db.execute("UPDATE reports SET status='rejected' WHERE id=?", (self.report,))
        doc = next((Path(self.tmp.name) / "documents" / "reports").glob("*.pdf"))
        doc.unlink()
        result = restore_full_backup(self.backup)
        self.assertEqual(result["schema_version"], 16)
        self.assertEqual(result["documents_restored"], 1)
        self.assertEqual(read_report_document(self.org, self.report), self.content)
        with database.transaction() as db:
            self.assertEqual(db.execute("SELECT status FROM reports WHERE id=?", (self.report,)).fetchone()[0], "pending_review")
        self.assertEqual(database.integrity_report()["integrity"], "ok")

    def test_corrupted_backup_is_rejected_without_changing_live_data(self):
        create_full_backup(self.backup)
        raw = bytearray(self.backup.read_bytes())
        raw[-20] ^= 0xFF
        self.backup.write_bytes(raw)
        with self.assertRaises(Exception):
            restore_full_backup(self.backup)
        self.assertEqual(read_report_document(self.org, self.report), self.content)

    def test_archive_validator_rejects_nested_document_paths(self):
        archive_path = Path(self.tmp.name) / "nested.zip"
        manifest = {
            "format_version": 1,
            "schema_version": 15,
            "files": {
                "database.sqlite3": {"sha256": "0" * 64, "size": 1},
                "documents/subdir/evil.pdf": {"sha256": "0" * 64, "size": 1},
            },
        }
        with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("manifest.json", json.dumps(manifest))
            archive.writestr("database.sqlite3", b"x")
            archive.writestr("documents/subdir/evil.pdf", b"x")
        with zipfile.ZipFile(archive_path, "r") as archive:
            with self.assertRaisesRegex(ValueError, "caminho"):
                _validate_archive(archive)

    def test_archive_validator_rejects_unsupported_compression(self):
        archive_path = Path(self.tmp.name) / "unsupported.zip"
        manifest = {
            "format_version": 1,
            "schema_version": 15,
            "files": {
                "database.sqlite3": {"sha256": "0" * 64, "size": 1},
            },
        }
        with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("manifest.json", json.dumps(manifest))
        with zipfile.ZipFile(archive_path, "a", compression=zipfile.ZIP_BZIP2) as archive:
            archive.writestr("database.sqlite3", b"x")
        with zipfile.ZipFile(archive_path, "r") as archive:
            with self.assertRaisesRegex(ValueError, "compressão"):
                _validate_archive(archive)

    def test_restore_rejects_missing_backup(self):
        with self.assertRaises(FileNotFoundError):
            restore_full_backup(Path(self.tmp.name) / "missing.zip")


if __name__ == "__main__":
    unittest.main()
