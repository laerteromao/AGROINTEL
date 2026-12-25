"""Testes de integridade referencial entre organizações e vínculos laboratoriais."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agrointel import database


class IntegrityTriggerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "integrity.db"
        self.path_patch = patch.object(database, "database_path", return_value=self.path)
        self.path_patch.start()
        database.initialize_database()
        self.db = database.connect()
        self.org_a, self.org_b = "org-a", "org-b"
        self.db.executemany(
            "INSERT INTO organizations(id,name) VALUES(?,?)",
            [(self.org_a, "Organização A"), (self.org_b, "Organização B")],
        )
        self.db.executemany(
            "INSERT INTO properties(id,organization_id,name) VALUES(?,?,?)",
            [("prop-a", self.org_a, "Propriedade A"),
             ("prop-b", self.org_b, "Propriedade B")],
        )
        self.db.executemany(
            "INSERT INTO fields(id,organization_id,property_id,code) VALUES(?,?,?,?)",
            [("field-a", self.org_a, "prop-a", "A1"),
             ("field-b", self.org_b, "prop-b", "B1")],
        )
        self.db.executemany(
            "INSERT INTO samples(id,organization_id,sample_code) VALUES(?,?,?)",
            [("sample-a", self.org_a, "SA"), ("sample-b", self.org_b, "SB")],
        )
        self.db.executemany(
            "INSERT INTO laboratories(id,organization_id,name) VALUES(?,?,?)",
            [("lab-a", self.org_a, "Lab A"), ("lab-b", self.org_b, "Lab B")],
        )
        self.db.executemany(
            "INSERT INTO reports(id,organization_id,laboratory_id,report_code) VALUES(?,?,?,?)",
            [("report-a", self.org_a, "lab-a", "RA"),
             ("report-b", self.org_b, "lab-b", "RB")],
        )
        self.rev_a, self.rev_b = "rev-a", "rev-b"
        self.db.executemany(
            """INSERT INTO report_revisions(
               id,report_id,organization_id,version_number,revision_kind,reason,is_current
            ) VALUES(?,?,?,1,'original','Test fixture',1)""",
            [(self.rev_a, "report-a", self.org_a), (self.rev_b, "report-b", self.org_b)],
        )
        self.db.commit()

    def tearDown(self):
        self.db.close()
        self.path_patch.stop()
        self.tmp.cleanup()

    def test_field_cannot_be_created_or_moved_to_another_organizations_property(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "INSERT INTO fields(id,organization_id,property_id,code) VALUES(?,?,?,?)",
                ("bad-field", self.org_a, "prop-b", "BAD"),
            )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "UPDATE fields SET property_id=? WHERE id=?",
                ("prop-b", "field-a"),
            )

    def test_sample_field_link_checks_organization_on_insert_and_update(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "INSERT INTO sample_territory_links(id,sample_id,field_id) VALUES(?,?,?)",
                ("bad-link", "sample-a", "field-b"),
            )
        self.db.execute(
            "INSERT INTO sample_territory_links(id,sample_id,field_id) VALUES(?,?,?)",
            ("good-link", "sample-a", "field-a"),
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "UPDATE sample_territory_links SET field_id=? WHERE id=?",
                ("field-b", "good-link"),
            )

    def test_report_laboratory_checks_organization_on_insert_and_update(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "INSERT INTO reports(id,organization_id,laboratory_id,report_code) VALUES(?,?,?,?)",
                ("bad-report", self.org_a, "lab-b", "BAD"),
            )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "UPDATE reports SET laboratory_id=? WHERE id=?",
                ("lab-b", "report-a"),
            )

    def test_report_sample_link_checks_organization_on_insert_and_update(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "INSERT INTO report_samples(report_id,sample_id,laboratory_sample_label) VALUES(?,?,?)",
                ("report-a", "sample-b", "X"),
            )
        self.db.execute(
            "INSERT INTO report_samples(report_id,sample_id,laboratory_sample_label,report_revision_id) VALUES(?,?,?,?)",
            ("report-a", "sample-a", "A", self.rev_a),
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "UPDATE report_samples SET sample_id=? WHERE report_id=? AND sample_id=?",
                ("sample-b", "report-a", "sample-a"),
            )

    def test_parameter_and_unit_dimensions_are_controlled_in_database(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                """INSERT INTO parameters(id,code,preferred_name,dimension)
                   VALUES('bad-parameter','BAD','Dimensão inválida','banana')"""
            )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                """INSERT INTO measurement_units(id,code,symbol,name,dimension)
                   VALUES('bad-unit','BAD-U','u','Unidade inválida',NULL)"""
            )

    def test_laboratory_sample_label_is_unique_within_report(self):
        self.db.execute(
            "INSERT INTO samples(id,organization_id,sample_code) VALUES(?,?,?)",
            ("sample-a2", self.org_a, "SA2"),
        )
        self.db.execute(
            """INSERT INTO report_samples(
                report_id,sample_id,laboratory_sample_label,link_status,report_revision_id
            ) VALUES(?,?,?,'pending',?)""",
            ("report-a", "sample-a", "LAB-01", self.rev_a),
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                """INSERT INTO report_samples(
                    report_id,sample_id,laboratory_sample_label,link_status,report_revision_id
                ) VALUES(?,?,?,'pending',?)""",
                ("report-a", "sample-a2", " lab-01 ", self.rev_a),
            )

    def test_result_requires_non_null_sample_and_confirmed_link(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                """INSERT INTO lab_results(id,report_id,sample_id,original_parameter_label,original_value_text)
                   VALUES(?,?,?,?,?)""",
                ("result-null", "report-a", None, "pH", "5.2"),
            )
        self.db.execute(
            "INSERT INTO report_samples(report_id,sample_id,laboratory_sample_label,link_status,report_revision_id) VALUES(?,?,?,'pending',?)",
            ("report-a", "sample-a", "A", self.rev_a),
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                """INSERT INTO lab_results(id,report_id,sample_id,original_parameter_label,original_value_text)
                   VALUES(?,?,?,?,?)""",
                ("result-pending", "report-a", "sample-a", "pH", "5.2"),
            )
        self.db.execute(
            "UPDATE report_samples SET link_status='confirmed' WHERE report_id=? AND sample_id=?",
            ("report-a", "sample-a"),
        )
        self.db.execute(
            """INSERT INTO lab_results(id,report_id,sample_id,original_parameter_label,original_value_text,report_revision_id)
               VALUES(?,?,?,?,?,?)""",
            ("result-a", "report-a", "sample-a", "pH", "5.2", self.rev_a),
        )
        self.db.commit()
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "UPDATE report_samples SET link_status='rejected' WHERE report_id=? AND sample_id=?",
                ("report-a", "sample-a"),
            )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "DELETE FROM report_samples WHERE report_id=? AND sample_id=?",
                ("report-a", "sample-a"),
            )


if __name__ == "__main__":
    unittest.main()
