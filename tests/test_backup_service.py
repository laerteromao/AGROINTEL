"""Testes de backup e restauração integral do AGROINTEL."""
import os
import hashlib
import json
import zipfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agrointel import database
from agrointel.services import ensure_default_organization, create_report
from agrointel.document_storage import attach_report_document, read_report_document
from agrointel.backup_service import create_full_backup, restore_full_backup, list_document_anomalies, quarantine_document_anomalies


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
        self.assertEqual(result["schema_version"], 17)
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

    def test_restore_streams_archive_files_instead_of_reading_them_all_at_once(self):
        create_full_backup(self.backup)
        original_read = zipfile.ZipFile.read

        def manifest_only_read(archive, name, pwd=None):
            if name != "manifest.json":
                raise AssertionError("Backup members must be streamed with ZipFile.open().")
            return original_read(archive, name, pwd)

        with patch.object(zipfile.ZipFile, "read", manifest_only_read):
            result = restore_full_backup(self.backup)
        self.assertEqual(result["documents_restored"], 1)

    def test_restore_rejects_missing_backup(self):
        with self.assertRaises(FileNotFoundError):
            restore_full_backup(Path(self.tmp.name) / "missing.zip")


    def test_restore_rejects_noncanonical_document_paths(self):
        create_full_backup(self.backup)
        with zipfile.ZipFile(self.backup, "r") as source:
            manifest = json.loads(source.read("manifest.json"))
            members = {name: source.read(name) for name in source.namelist()
                       if name != "manifest.json"}
        sentinel = Path(self.tmp.name) / "must_not_be_created.txt"
        entry = "documents//" + str(sentinel).lstrip("/")
        payload = b"documento ficticio"
        members[entry] = payload
        manifest["files"][entry] = {
            "sha256": hashlib.sha256(payload).hexdigest(),
            "size": len(payload),
        }
        with zipfile.ZipFile(self.backup, "w") as target:
            target.writestr("manifest.json", json.dumps(manifest))
            for name, content in members.items():
                target.writestr(name, content)
        with self.assertRaises(ValueError):
            restore_full_backup(self.backup)
        self.assertFalse(sentinel.exists())


    def test_read_rejects_document_modified_after_attachment(self):
        with database.transaction() as db:
            key = db.execute(
                "SELECT document_storage_key FROM reports WHERE id=?", (self.report,)
            ).fetchone()[0]
        path = Path(self.tmp.name) / "documents" / "reports" / key
        path.write_bytes(b"%PDF-1.7\\nconteudo adulterado\\n")
        with self.assertRaises(ValueError):
            read_report_document(self.org, self.report)

    def test_backup_rejects_missing_or_modified_original_document(self):
        with database.transaction() as db:
            key = db.execute(
                "SELECT document_storage_key FROM reports WHERE id=?", (self.report,)
            ).fetchone()[0]
        path = Path(self.tmp.name) / "documents" / "reports" / key
        path.write_bytes(b"%PDF-1.7\\nconteudo adulterado\\n")
        with self.assertRaises(ValueError):
            create_full_backup(self.backup)
        path.unlink()
        with self.assertRaises((ValueError, FileNotFoundError)):
            create_full_backup(self.backup)


    def test_known_system_file_does_not_block_backup(self):
        root = Path(self.tmp.name) / "documents" / "reports"
        (root / "Thumbs.db").write_bytes(b"cache ficticio")
        result = create_full_backup(self.backup)
        self.assertEqual(result["files"], 2)
        self.assertTrue(self.backup.is_file())

    def test_orphan_document_can_be_quarantined_only_with_confirmation(self):
        root = Path(self.tmp.name) / "documents" / "reports"
        orphan = root / "documento-sem-registro.pdf"
        orphan.write_bytes(b"%PDF-1.4\\n" + "órfão fictício".encode("utf-8"))
        anomalies = list_document_anomalies()
        self.assertIn("documento-sem-registro.pdf", [item["name"] for item in anomalies])
        with self.assertRaises(ValueError):
            quarantine_document_anomalies(confirmed=False)
        moved = quarantine_document_anomalies(confirmed=True)
        self.assertTrue(moved)
        self.assertFalse(orphan.exists())
        self.assertTrue(all(Path(item["quarantine_path"]).is_file() for item in moved))
        create_full_backup(self.backup)


if __name__ == "__main__":
    unittest.main()
