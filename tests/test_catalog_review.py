"""Testes de aprovação auditável do catálogo técnico."""
import os
import tempfile
import unittest
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agrointel import database
from agrointel.services import (
    ensure_default_organization, create_technical_source, create_catalog_item,
    create_analytical_method, create_analytical_compatibility,
    set_catalog_item_status, review_analytical_compatibility,
)


class CatalogReviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"AGROINTEL_DATA_DIR": self.tmp.name})
        self.env.start()
        database.initialize_database()
        self.org = ensure_default_organization()
        self.reviewer = "Revisor fictício"

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_matrix_parameter_unit_and_method_can_be_approved_with_audit(self):
        matrix = create_catalog_item("matrices", "SOIL", "Solo")
        parameter = create_catalog_item("parameters", "PH", "pH", dimension="dimensionless")
        unit = create_catalog_item(
            "measurement_units", "UNITLESS", "1", dimension="dimensionless", unit_name="adimensional"
        )
        source = create_technical_source("Fonte técnica fictícia")
        verify_status = "verified"
        from agrointel.services import verify_technical_source
        verify_technical_source(source, verify_status, self.reviewer, "Fonte conferida")

        for table, item in (("matrices", matrix), ("parameters", parameter),
                            ("measurement_units", unit)):
            set_catalog_item_status(table, item, "under_review", self.reviewer, "Encaminhado para revisão")
            set_catalog_item_status(table, item, "approved", self.reviewer, "Aprovado após conferência")

        method = create_analytical_method("M-PH", "Método pH", source)
        set_catalog_item_status("analytical_methods", method, "under_review", self.reviewer, "Encaminhado")
        set_catalog_item_status("analytical_methods", method, "approved", self.reviewer, "Método conferido")

        with database.transaction() as db:
            statuses = [
                db.execute(f"SELECT status FROM {table} WHERE id=?", (item,)).fetchone()["status"]
                for table, item in (("matrices", matrix), ("parameters", parameter),
                                    ("measurement_units", unit), ("analytical_methods", method))
            ]
            event = db.execute(
                """SELECT actor_label,before_json,after_json FROM audit_events
                   WHERE entity_type='parameters' AND entity_id=? ORDER BY rowid DESC LIMIT 1""",
                (parameter,),
            ).fetchone()
        self.assertEqual(statuses, ["approved", "approved", "approved", "approved"])
        self.assertEqual(event["actor_label"], self.reviewer)
        self.assertIn('"status": "under_review"', event["before_json"])
        self.assertIn('"status": "approved"', event["after_json"])

    def test_compatibility_rejection_is_a_valid_audited_state(self):
        source = create_technical_source("Fonte não verificada")
        matrix = create_catalog_item("matrices", "M1", "Matriz")
        parameter = create_catalog_item("parameters", "P1", "Parâmetro", dimension="dimensionless")
        unit = create_catalog_item("measurement_units", "U1", "u", dimension="dimensionless", unit_name="Unidade")
        method = create_analytical_method("M1", "Método", source)
        compatibility = create_analytical_compatibility(
            matrix, parameter, method, unit, source_id=source
        )
        review_analytical_compatibility(
            compatibility, False, self.reviewer, "Compatibilidade rejeitada na conferência"
        )
        with database.transaction() as db:
            row = db.execute(
                "SELECT status,review_decision,reviewer_label FROM analytical_compatibilities WHERE id=?",
                (compatibility,),
            ).fetchone()
            event = db.execute(
                """SELECT actor_label,before_json,after_json FROM audit_events
                   WHERE entity_type='analytical_compatibility' AND entity_id=?
                   ORDER BY rowid DESC LIMIT 1""",
                (compatibility,),
            ).fetchone()
        self.assertEqual(row["status"], "suspended")
        self.assertEqual(row["review_decision"], "rejected")
        self.assertEqual(row["reviewer_label"], self.reviewer)
        self.assertEqual(event["actor_label"], self.reviewer)
        self.assertIn('"review_decision": "rejected"', event["after_json"])


if __name__ == "__main__":
    unittest.main()
