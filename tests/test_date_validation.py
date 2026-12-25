"""Validação estrita de datas de emissão, coleta e vigência."""
import os
import tempfile
import unittest
from datetime import date
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agrointel import database
from agrointel.services import (
    ensure_default_organization, create_sample, create_report,
    create_technical_source, verify_technical_source, create_catalog_item,
    set_catalog_item_status, create_analytical_method, create_analytical_compatibility,
    create_unit_conversion_rule,
)


class DateValidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"AGROINTEL_DATA_DIR": self.tmp.name})
        self.env.start()
        database.initialize_database()
        self.org = ensure_default_organization()
        self.reviewer = "Revisor fictício"
        self.source = create_technical_source("Fonte de datas")
        verify_technical_source(self.source, "verified", self.reviewer, "Fonte conferida")
        self.matrix = create_catalog_item("matrices", "M-DATE", "Matriz")
        self.parameter = create_catalog_item("parameters", "P-DATE", "Parâmetro", dimension="dimensionless")
        self.unit = create_catalog_item("measurement_units", "U-DATE", "1", dimension="dimensionless", unit_name="adimensional")
        for table, item in (("parameters", self.parameter), ("measurement_units", self.unit)):
            set_catalog_item_status(table, item, "under_review", self.reviewer, "Encaminhado")
            set_catalog_item_status(table, item, "approved", self.reviewer, "Aprovado")
        self.method = create_analytical_method("M-DATE", "Método", self.source)

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_iso_date_parser_rejects_free_text_and_invalid_calendar_dates(self):
        from agrointel.services import _parse_iso_date
        self.assertEqual(_parse_iso_date("2026-12-25", "Data"), "2026-12-25")
        self.assertEqual(_parse_iso_date(date(2026, 12, 25), "Data"), "2026-12-25")
        for value in ("25/12/2026", "2026-13-01", "2026-02-30", "2026-1-2"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    _parse_iso_date(value, "Data")

    def test_report_issue_date_and_sample_collection_date_are_validated(self):
        with self.assertRaises(ValueError):
            create_report(self.org, "BAD-DATE-REPORT", issued_at="25/12/2026")
        with self.assertRaises(ValueError):
            create_sample(self.org, "BAD-DATE-SAMPLE", collected_at="2026-02-30")
        self.assertTrue(create_report(self.org, "GOOD-DATE-REPORT", issued_at="2026-12-25"))
        self.assertTrue(create_sample(self.org, "GOOD-DATE-SAMPLE", collected_at="2026-12-25"))

    def test_compatibility_and_conversion_rule_validate_vigency_dates(self):
        with self.assertRaises(ValueError):
            create_analytical_compatibility(
                self.matrix, self.parameter, self.method, self.unit,
                source_id=self.source, valid_from="31/12/2026",
            )
        with self.assertRaises(ValueError):
            create_unit_conversion_rule(
                parameter_id=self.parameter, source_unit_id=self.unit, target_unit_id=self.unit,
                factor_decimal="1", source_id=self.source, reason="Teste",
                valid_until="2026-02-30",
            )

    def test_validity_uses_explicit_local_calendar_date(self):
        from agrointel.services import _is_within_validity
        today = date(2026, 12, 25)
        self.assertTrue(_is_within_validity("2026-12-25", "2026-12-25", today=today))
        self.assertFalse(_is_within_validity("2026-12-26", None, today=today))
        self.assertFalse(_is_within_validity(None, "2026-12-24", today=today))


if __name__ == "__main__":
    unittest.main()
