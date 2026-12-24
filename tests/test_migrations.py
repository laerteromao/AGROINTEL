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
        if version >= 6:
            database._run_migration(db, database.SCHEMA_V6, 6)
        if version >= 7:
            database._run_migration(db, database.SCHEMA_V7, 7)
        if version >= 8:
            database._run_migration(db, database.SCHEMA_V8, 8)
        if version >= 9:
            database._run_migration(db, database.SCHEMA_V9, 9)
        if version >= 10:
            database._run_migration(db, database.SCHEMA_V10, 10)
        if version >= 11:
            database._run_migration(db, database.SCHEMA_V11, 11)
        if version >= 12:
            database._run_migration(db, database.SCHEMA_V12, 12)
        if version >= 13:
            database._run_migration(db, database.SCHEMA_V13, 13)
        if version >= 14:
            database._run_migration(db, database.SCHEMA_V14, 14)
        if version >= 15:
            database._run_migration(db, database.SCHEMA_V15, 15)
        db.close()

    def upgrade(self):
        with patch.object(database, "database_path", return_value=self.path):
            database.initialize_database()
            return database.integrity_report()

    def test_fresh_database_reaches_v16(self):
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 16)
        self.assertEqual(report["integrity"], "ok")
        self.assertEqual(report["foreign_key_violations"], [])

    def test_v1_database_upgrades_to_v16(self):
        self.make_database_at(1)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 16)
        with sqlite3.connect(self.path) as db:
            columns = {row[1] for row in db.execute("PRAGMA table_info(reports)")}
            self.assertIn("document_sha256", columns)
            self.assertIn("document_storage_key", columns)
            self.assertIn("document_size_bytes", columns)

    def test_v2_database_upgrades_to_v16(self):
        self.make_database_at(2)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 16)
        with sqlite3.connect(self.path) as db:
            names = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger'"
            )}
            self.assertIn("trg_report_sample_protect_results_delete", names)

    def test_v3_database_upgrades_to_v16(self):
        self.make_database_at(3)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 16)
        with sqlite3.connect(self.path) as db:
            names = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger'"
            )}
            self.assertIn("trg_lab_result_sample_required_insert", names)

    def test_v4_database_upgrades_to_v16(self):
        self.make_database_at(4)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 16)
        with sqlite3.connect(self.path) as db:
            columns = {row[1] for row in db.execute("PRAGMA table_info(reports)")}
            self.assertIn("document_storage_key", columns)
            self.assertIn("document_size_bytes", columns)


    def test_v5_database_upgrades_to_v16_and_backfills_report_results(self):
        self.make_database_at(5)
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO organizations(id,name) VALUES('org','Org')")
            db.execute("INSERT INTO reports(id,organization_id,report_code) VALUES('report','org','R-1')")
            db.execute("INSERT INTO samples(id,organization_id,sample_code) VALUES('sample','org','S-1')")
            db.execute("INSERT INTO report_samples(report_id,sample_id,link_status) VALUES('report','sample','confirmed')")
            db.execute("""INSERT INTO lab_results(
                id,report_id,sample_id,original_parameter_label,original_value_text
            ) VALUES('result','report','sample','P','12')""")
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 16)
        self.assertEqual(report["integrity"], "ok")
        self.assertEqual(report["foreign_key_violations"], [])
        with sqlite3.connect(self.path) as db:
            revision = db.execute(
                "SELECT id,version_number,is_current,revision_kind FROM report_revisions WHERE report_id='report'"
            ).fetchone()
            result_revision = db.execute(
                "SELECT report_revision_id FROM lab_results WHERE id='result'"
            ).fetchone()[0]
            self.assertIsNotNone(revision)
            self.assertEqual(revision[1:], (1, 1, "original"))
            self.assertEqual(result_revision, revision[0])


    def test_v6_database_upgrades_to_v16_catalog(self):
        self.make_database_at(6)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 16)
        self.assertEqual(report["integrity"], "ok")
        self.assertEqual(report["foreign_key_violations"], [])
        with sqlite3.connect(self.path) as db:
            tables = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )}
            self.assertTrue({
                "technical_sources", "matrices", "parameters",
                "measurement_units", "analytical_methods",
                "analytical_compatibilities"
            }.issubset(tables))
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("""INSERT INTO matrices(id,code,name,status)
                              VALUES('m','soil','Solo','approved')""")
                db.execute("""INSERT INTO matrices(id,code,name,status)
                              VALUES('m2','soil','Solo duplicado','approved')""")
            db.rollback()

    def test_v7_database_upgrades_to_v16_result_catalog_links(self):
        self.make_database_at(7)
        self.upgrade()
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 16)
            names={row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            self.assertIn("lab_result_catalog_links", names)

    def test_v8_database_upgrades_to_v16_normalization_tables(self):
        self.make_database_at(8)
        report=self.upgrade()
        self.assertEqual(report["schema_version"], 16)
        self.assertEqual(report["integrity"],"ok")
        with sqlite3.connect(self.path) as db:
            names={row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            self.assertTrue({"unit_conversion_rules","lab_result_normalizations"}.issubset(names))

    def test_v9_database_upgrades_to_v16_source_review_history(self):
        self.make_database_at(9)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 16)
        self.assertEqual(report["integrity"], "ok")
        self.assertEqual(report["foreign_key_violations"], [])
        with sqlite3.connect(self.path) as db:
            names = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            self.assertIn("technical_source_reviews", names)


    def test_v10_legacy_approvals_are_reopened_with_explicit_migration_history(self):
        self.make_database_at(10)
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO technical_sources(id,title,verification_status) VALUES('src','Fonte legada','verified')")
            db.execute("INSERT INTO matrices(id,code,name,status) VALUES('m','M-LEG','Matriz legada','approved')")
            db.execute("INSERT INTO parameters(id,code,preferred_name,status) VALUES('p','P-LEG','Parâmetro legado','approved')")
            db.execute("INSERT INTO measurement_units(id,code,symbol,name,status) VALUES('u','U-LEG','u','Unidade legada','approved')")
            db.execute("INSERT INTO analytical_methods(id,code,name,source_id,status) VALUES('met','MET-LEG','Método legado','src','approved')")
            db.execute("""INSERT INTO analytical_compatibilities(
                id,matrix_id,parameter_id,method_id,input_unit_id,source_id,status
            ) VALUES('comp','m','p','met','u','src','approved')""")
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 16)
        self.assertEqual(report["integrity"], "ok")
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT status FROM matrices WHERE id='m'").fetchone()[0], "under_review")
            self.assertEqual(db.execute("SELECT status FROM analytical_compatibilities WHERE id='comp'").fetchone()[0], "under_review")
            item_review = db.execute("""SELECT reviewer_label,reason FROM catalog_item_reviews
                WHERE entity_type='matrices' AND entity_id='m'""").fetchone()
            compatibility_review = db.execute("""SELECT reviewer_label,reason FROM analytical_compatibility_reviews
                WHERE compatibility_id='comp'""").fetchone()
            self.assertEqual(item_review[0], "migração schema v11")
            self.assertIn("Estado legado migrado", item_review[1])
            self.assertEqual(compatibility_review[0], "migração schema v11")
            self.assertIn("Estado legado migrado", compatibility_review[1])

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


    def test_v11_database_upgrades_to_v16_with_version_lineage(self):
        self.make_database_at(11)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 16)
        self.assertEqual(report["integrity"], "ok")
        self.assertEqual(report["foreign_key_violations"], [])
        with sqlite3.connect(self.path) as db:
            for table in ("matrices", "parameters", "measurement_units",
                          "analytical_methods", "analytical_compatibilities"):
                columns = {row[1] for row in db.execute(f"PRAGMA table_info({table})")}
                self.assertIn("supersedes_id", columns)
            triggers = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger'"
            )}
            self.assertIn("trg_matrix_successor_valid", triggers)
            self.assertIn("trg_compatibility_lineage_immutable", triggers)
            self.assertIn("trg_compatibility_root_version_valid", triggers)
            self.assertIn("trg_compatibility_no_reopen_as_draft", triggers)
            self.assertIn("trg_compatibility_obsolete_terminal", triggers)
            self.assertIn("trg_source_status_preserves_approved_dependencies", triggers)
            self.assertIn("trg_matrix_status_preserves_approved_compatibilities", triggers)
            self.assertIn("trg_parameter_status_preserves_approved_compatibilities", triggers)
            self.assertIn("trg_method_status_preserves_approved_compatibilities", triggers)
            self.assertIn("trg_unit_status_preserves_approved_dependencies", triggers)
            self.assertIn("trg_source_status_requires_review_context", triggers)
            self.assertIn("trg_source_metadata_locked_after_review", triggers)
            self.assertIn("trg_source_review_cannot_return_to_unverified", triggers)
            self.assertIn("trg_matrix_review_context_guard", triggers)
            self.assertIn("trg_source_status_clear_review_context", triggers)



    def test_v12_database_upgrades_to_v16_metadata_audit(self):
        self.make_database_at(12)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 16)
        self.assertEqual(report["integrity"], "ok")
        self.assertEqual(report["foreign_key_violations"], [])
        with sqlite3.connect(self.path) as db:
            names = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )}
            self.assertIn("catalog_item_metadata_reviews", names)
            source_review_columns = {row[1] for row in db.execute("PRAGMA table_info(technical_source_reviews)")}
            self.assertIn("snapshot_json", source_review_columns)
            triggers = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger'"
            )}
            self.assertIn("trg_compatibility_metadata_edit_history", triggers)

    def test_v13_database_upgrades_to_v16_forced_password_flag(self):
        self.make_database_at(13)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 16)
        with sqlite3.connect(self.path) as db:
            columns = {row[1] for row in db.execute("PRAGMA table_info(users)")}
            self.assertIn("must_change_password", columns)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM users").fetchone()[0], 0)

    def test_v14_database_upgrades_to_v16_forced_password_flag(self):
        self.make_database_at(14)
        with sqlite3.connect(self.path) as db:
            db.execute(
                "INSERT INTO users(id,username,display_name,password_hash,role) VALUES('u','operador','Operador','hash','data_entry')"
            )
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 16)
        with sqlite3.connect(self.path) as db:
            columns = {row[1] for row in db.execute("PRAGMA table_info(users)")}
            self.assertIn("must_change_password", columns)
            self.assertEqual(db.execute("SELECT must_change_password FROM users WHERE id='u'").fetchone()[0], 1)

    def test_v15_database_upgrades_to_v16_actor_audit(self):
        self.make_database_at(15)
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO organizations(id,name) VALUES('org','Org')")
            db.execute(
                "INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action) VALUES('legacy','org','sample','s1','created')"
            )
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 16)
        with sqlite3.connect(self.path) as db:
            columns = {row[1] for row in db.execute("PRAGMA table_info(audit_events)")}
            self.assertIn("actor_user_id", columns)
            self.assertIsNone(db.execute("SELECT actor_user_id FROM audit_events WHERE id='legacy'").fetchone()[0])
            triggers = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='trigger'")}
            self.assertIn("trg_audit_events_actor_active", triggers)
            self.assertIn("trg_audit_events_no_update", triggers)
            self.assertIn("trg_audit_events_no_delete", triggers)

if __name__ == "__main__":
    unittest.main()

