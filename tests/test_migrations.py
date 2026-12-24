"""Testes de upgrade e atomicidade das migrações SQLite."""
import sqlite3
import tempfile
import unittest
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agrointel import database


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "migration.db"

    def tearDown(self):
        self.tmp.cleanup()

    def make_database_at(self, version):
        db = sqlite3.connect(self.path)
        db.execute("PRAGMA foreign_keys=ON")
        database._run_migration(db, database.SCHEMA_V1, 1)
        if version >= 2:
            database._run_migration(db, database.SCHEMA_V2, 2)
        if version >= 3:
            database._run_migration(db, database.SCHEMA_V3, 3)
        if version >= 4:
            database._run_migration(db, database.SCHEMA_V4, 4)
        if version >= 5:
            database._run_migration(db, database.SCHEMA_V5, 5)
        db.close()

    def upgrade(self):
        with patch.object(database, "database_path", return_value=self.path):
            database.initialize_database()
            return database.integrity_report()

    def test_fresh_database_reaches_v6(self):
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 6)
        self.assertEqual(report["integrity"], "ok")
        self.assertEqual(report["foreign_key_violations"], [])

    def test_v1_database_upgrades_to_v6(self):
        self.make_database_at(1)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 6)
        with sqlite3.connect(self.path) as db:
            columns = {row[1] for row in db.execute("PRAGMA table_info(reports)")}
            self.assertIn("document_sha256", columns)
            self.assertIn("document_storage_key", columns)
            self.assertIn("document_size_bytes", columns)

    def test_v2_database_upgrades_to_v5(self):
        self.make_database_at(2)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 6)
        with sqlite3.connect(self.path) as db:
            names = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger'"
            )}
            self.assertIn("trg_report_sample_protect_results_delete", names)

    def test_v3_database_upgrades_to_v5(self):
        self.make_database_at(3)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 6)
        with sqlite3.connect(self.path) as db:
            names = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger'"
            )}
            self.assertIn("trg_lab_result_sample_required_insert", names)

    def test_v4_database_upgrades_to_v5(self):
        self.make_database_at(4)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 6)
        with sqlite3.connect(self.path) as db:
            columns = {row[1] for row in db.execute("PRAGMA table_info(reports)")}
            self.assertIn("document_storage_key", columns)
            self.assertIn("document_size_bytes", columns)

    def test_failed_migration_rolls_back_ddl_and_version(self):
        db = sqlite3.connect(self.path)
        try:
            with self.assertRaises(sqlite3.OperationalError):
                database._run_migration(
                    db,
                    "CREATE TABLE should_rollback(id TEXT); THIS IS NOT SQL;",
                    1,
                )
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 0)
            self.assertIsNone(db.execute(
                "SELECT name FROM sqlite_master WHERE name='should_rollback'"
            ).fetchone())
        finally:
            db.close()


if __name__ == "__main__":
    unittest.main()
