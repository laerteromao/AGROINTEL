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
        if version >= 16:
            database._run_migration(db, database.SCHEMA_V16, 16)
        if version >= 17:
            database._run_migration(db, database.SCHEMA_V17, 17)
        db.close()

    def upgrade(self):
        with patch.object(database, "database_path", return_value=self.path):
            database.initialize_database()
            return database.integrity_report()

    def test_fresh_database_reaches_v15(self):
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 18)
        self.assertEqual(report["integrity"], "ok")
        self.assertEqual(report["foreign_key_violations"], [])

    def test_v1_database_upgrades_to_v18(self):
        self.make_database_at(1)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 18)
        with sqlite3.connect(self.path) as db:
            columns = {row[1] for row in db.execute("PRAGMA table_info(reports)")}
            self.assertIn("document_sha256", columns)
            self.assertIn("document_storage_key", columns)
            self.assertIn("document_size_bytes", columns)

    def test_v2_database_upgrades_to_v18(self):
        self.make_database_at(2)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 18)
        with sqlite3.connect(self.path) as db:
            names = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger'"
            )}
            self.assertIn("trg_report_sample_protect_results_delete", names)

    def test_v3_database_upgrades_to_v18(self):
        self.make_database_at(3)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 18)
        with sqlite3.connect(self.path) as db:
            names = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger'"
            )}
            self.assertIn("trg_lab_result_sample_required_insert", names)

    def test_v4_database_upgrades_to_v18(self):
        self.make_database_at(4)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 18)
        with sqlite3.connect(self.path) as db:
            columns = {row[1] for row in db.execute("PRAGMA table_info(reports)")}
            self.assertIn("document_storage_key", columns)
            self.assertIn("document_size_bytes", columns)


    def test_v5_database_upgrades_to_v18_and_backfills_report_results(self):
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
        self.assertEqual(report["schema_version"], 18)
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


    def test_v6_database_upgrades_to_v18_catalog(self):
        self.make_database_at(6)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 18)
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

    def test_v7_database_upgrades_to_v18_result_catalog_links(self):
        self.make_database_at(7)
        self.upgrade()
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 18)
            names={row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            self.assertIn("lab_result_catalog_links", names)

    def test_v8_database_upgrades_to_v18_normalization_tables(self):
        self.make_database_at(8)
        report=self.upgrade()
        self.assertEqual(report["schema_version"], 18)
        self.assertEqual(report["integrity"],"ok")
        with sqlite3.connect(self.path) as db:
            names={row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            self.assertTrue({"unit_conversion_rules","lab_result_normalizations"}.issubset(names))

    def test_v9_database_upgrades_to_v18_source_review_history(self):
        self.make_database_at(9)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 18)
        self.assertEqual(report["integrity"], "ok")
        self.assertEqual(report["foreign_key_violations"], [])
        with sqlite3.connect(self.path) as db:
            names = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            self.assertIn("technical_source_reviews", names)

    def test_v10_database_upgrades_to_v18_and_backfills_current_links(self):
        self.make_database_at(10)
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO organizations(id,name) VALUES('org','Org')")
            db.execute("INSERT INTO reports(id,organization_id,report_code) VALUES('report','org','R-11')")
            db.execute("""INSERT INTO report_revisions(
                id,report_id,organization_id,version_number,revision_kind,reason,is_current
            ) VALUES('revision','report','org',1,'original','Teste de migração',1)""")
            db.execute("INSERT INTO samples(id,organization_id,sample_code) VALUES('sample','org','S-11')")
            db.execute("INSERT INTO report_samples(report_id,sample_id,link_status) VALUES('report','sample','confirmed')")
            db.execute("""INSERT INTO lab_results(
                id,report_id,sample_id,original_parameter_label,original_value_text
            ) VALUES('result','report','sample','P','12')""")
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 18)
        self.assertEqual(report["integrity"], "ok")
        self.assertEqual(report["foreign_key_violations"], [])
        with sqlite3.connect(self.path) as db:
            link_revision = db.execute(
                "SELECT report_revision_id FROM report_samples WHERE report_id='report'"
            ).fetchone()[0]
            result_status = db.execute(
                "SELECT record_status FROM lab_results WHERE id='result'"
            ).fetchone()[0]
            self.assertIsNotNone(link_revision)
            self.assertEqual(result_status, "active")

    def test_v11_database_upgrades_to_v18_label_triggers(self):
        self.make_database_at(11)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 18)
        self.assertEqual(report["integrity"], "ok")
        self.assertEqual(report["foreign_key_violations"], [])
        with sqlite3.connect(self.path) as db:
            names = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger'"
            )}
            self.assertIn("trg_report_sample_label_unique_insert", names)
            self.assertIn("trg_report_sample_label_unique_update", names)

    def test_v12_database_upgrades_to_v18_immutable_audit(self):
        self.make_database_at(12)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 18)
        self.assertEqual(report["integrity"], "ok")
        self.assertEqual(report["foreign_key_violations"], [])
        with sqlite3.connect(self.path) as db:
            audit_columns = {row[1] for row in db.execute("PRAGMA table_info(audit_events)")}
            triggers = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger'"
            )}
        self.assertTrue({"actor_label","before_json","after_json"}.issubset(audit_columns))
        self.assertIn("trg_audit_events_no_update", triggers)
        self.assertIn("trg_audit_events_no_delete", triggers)
        self.assertIn("trg_lab_results_original_immutable_update", triggers)
        self.assertIn("trg_lab_results_no_delete", triggers)

    def test_v13_database_upgrades_to_v18_compatibility_decision(self):
        self.make_database_at(13)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 18)
        self.assertEqual(report["integrity"], "ok")
        self.assertEqual(report["foreign_key_violations"], [])
        with sqlite3.connect(self.path) as db:
            columns = {row[1] for row in db.execute("PRAGMA table_info(analytical_compatibilities)")}
        self.assertIn("review_decision", columns)

    def test_v14_database_upgrades_to_v18_parameter_bound_conversion(self):
        self.make_database_at(14)
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 18)
        self.assertEqual(report["integrity"], "ok")
        self.assertEqual(report["foreign_key_violations"], [])
        with sqlite3.connect(self.path) as db:
            columns = {row[1] for row in db.execute("PRAGMA table_info(unit_conversion_rules)")}
            triggers = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger'"
            )}
        self.assertIn("parameter_id", columns)
        self.assertIn("trg_unit_conversion_parameter_required_insert", triggers)
        self.assertIn("trg_unit_conversion_parameter_required_update", triggers)
        self.assertIn("trg_parameter_dimension_control_insert", triggers)
        self.assertIn("trg_unit_dimension_control_insert", triggers)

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


    def test_v15_migration_reopens_closed_report_with_stale_revision_records(self):
        self.make_database_at(15)
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO organizations(id,name) VALUES('org-n04','Org')")
            db.execute(
                "INSERT INTO reports(id,organization_id,report_code,status) "
                "VALUES('report-n04','org-n04','R-N04','accepted')"
            )
            db.execute(
                "INSERT INTO samples(id,organization_id,sample_code) "
                "VALUES('sample-n04','org-n04','S-N04')"
            )
            db.execute("""INSERT INTO report_revisions(
                id,report_id,organization_id,version_number,revision_kind,reason,is_current
            ) VALUES('revision-old','report-n04','org-n04',1,'original','Original',1)""")
            db.execute("""INSERT INTO report_samples(
                report_id,sample_id,laboratory_sample_label,link_status,report_revision_id
            ) VALUES('report-n04','sample-n04','PONTO 01','confirmed','revision-old')""")
            db.execute("""INSERT INTO lab_results(
                id,report_id,sample_id,original_parameter_label,original_value_text,
                quality_status,report_revision_id,record_status
            ) VALUES('result-n04','report-n04','sample-n04','P','12','accepted','revision-old','active')""")
            db.execute("UPDATE report_revisions SET is_current=0 WHERE id='revision-old'")
            db.execute("""INSERT INTO report_revisions(
                id,report_id,organization_id,version_number,revision_kind,reason,is_current
            ) VALUES('revision-current','report-n04','org-n04',2,'official_correction','Retificação',1)""")

        report = self.upgrade()

        self.assertEqual(report["schema_version"], 18)
        self.assertEqual(report["integrity"], "ok")
        self.assertEqual(report["foreign_key_violations"], [])
        with sqlite3.connect(self.path) as db:
            status = db.execute(
                "SELECT status FROM reports WHERE id='report-n04'"
            ).fetchone()[0]
            result_status = db.execute(
                "SELECT record_status FROM lab_results WHERE id='result-n04'"
            ).fetchone()[0]
            history = db.execute(
                "SELECT COUNT(*) FROM report_sample_link_history WHERE report_id='report-n04'"
            ).fetchone()[0]
            active_links = db.execute(
                "SELECT COUNT(*) FROM report_samples WHERE report_id='report-n04'"
            ).fetchone()[0]
        self.assertEqual(status, "pending_review")
        self.assertEqual(result_status, "superseded")
        self.assertEqual(history, 1)
        self.assertEqual(active_links, 0)


    def test_v17_database_upgrades_to_v18_sample_archiving(self):
        self.make_database_at(17)
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO organizations(id,name) VALUES('org-v18','Org')")
            db.execute(
                "INSERT INTO samples(id,organization_id,sample_code) "
                "VALUES('sample-v18','org-v18','S-V18')"
            )
        report = self.upgrade()
        self.assertEqual(report["schema_version"], 18)
        self.assertEqual(report["integrity"], "ok")
        with sqlite3.connect(self.path) as db:
            columns = {row[1] for row in db.execute("PRAGMA table_info(samples)")}
            status = db.execute(
                "SELECT status FROM samples WHERE id='sample-v18'"
            ).fetchone()[0]
        self.assertIn("status", columns)
        self.assertEqual(status, "active")


if __name__ == "__main__":
    unittest.main()
