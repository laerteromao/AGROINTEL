"""Regras de conversão dimensional vinculadas a parâmetro analítico."""
import os
import tempfile
import unittest
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agrointel import database
from agrointel.services import (
    ensure_default_organization, create_technical_source, verify_technical_source,
    create_catalog_item, set_catalog_item_status, create_unit_conversion_rule,
    review_unit_conversion_rule,
)


class UnitConversionRuleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"AGROINTEL_DATA_DIR": self.tmp.name})
        self.env.start()
        database.initialize_database()
        self.org = ensure_default_organization()
        self.reviewer = "Revisor fictício"
        self.source = create_technical_source("Fonte de conversão fictícia")
        verify_technical_source(self.source, "verified", self.reviewer, "Fonte conferida")
        self.parameter = create_catalog_item(
            "parameters", "P-MASS", "Concentração mássica", dimension="mass_concentration"
        )
        self.unit_mg_l = create_catalog_item(
            "measurement_units", "MG-L", "mg/L", dimension="mass_concentration", unit_name="miligrama por litro"
        )
        self.unit_g_l = create_catalog_item(
            "measurement_units", "G-L", "g/L", dimension="mass_concentration", unit_name="grama por litro"
        )
        self.unit_cmol = create_catalog_item(
            "measurement_units", "CMOL-DM3", "cmolc/dm³", dimension="charge_concentration", unit_name="centimol de carga por decímetro cúbico"
        )
        for table, item in (("parameters", self.parameter), ("measurement_units", self.unit_mg_l),
                            ("measurement_units", self.unit_g_l), ("measurement_units", self.unit_cmol)):
            set_catalog_item_status(table, item, "under_review", self.reviewer, "Encaminhado")
            set_catalog_item_status(table, item, "approved", self.reviewer, "Aprovado")

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_conversion_rule_is_bound_to_parameter_and_matching_dimension(self):
        rule = create_unit_conversion_rule(
            source_unit_id=self.unit_mg_l,
            target_unit_id=self.unit_g_l,
            parameter_id=self.parameter,
            factor_decimal="0.001",
            source_id=self.source,
            reason="Conversão de mg/L para g/L",
        )
        review_unit_conversion_rule(rule, True, self.reviewer, "Regra conferida")
        with database.transaction() as db:
            row = db.execute(
                "SELECT parameter_id,status FROM unit_conversion_rules WHERE id=?", (rule,)
            ).fetchone()
        self.assertEqual(row["parameter_id"], self.parameter)
        self.assertEqual(row["status"], "approved")

    def test_conversion_between_different_dimensions_is_rejected(self):
        with self.assertRaises(ValueError):
            create_unit_conversion_rule(
                source_unit_id=self.unit_mg_l,
                target_unit_id=self.unit_cmol,
                parameter_id=self.parameter,
                factor_decimal="1",
                source_id=self.source,
                reason="Conversão dimensionalmente inválida",
            )

    def test_parameter_and_unit_dimensions_are_mandatory_and_controlled(self):
        with self.assertRaises(ValueError):
            create_catalog_item("parameters", "P-NODIM", "Sem dimensão")
        with self.assertRaises(ValueError):
            create_catalog_item("measurement_units", "U-NODIM", "Unidade sem dimensão", unit_name="unidade")
        with self.assertRaises(ValueError):
            create_catalog_item("parameters", "P-UNKNOWN", "Dimensão desconhecida", dimension="banana")


if __name__ == "__main__":
    unittest.main()
