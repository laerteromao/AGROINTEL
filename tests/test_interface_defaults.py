"""Regressões dos valores padrão da interface Streamlit."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from agrointel.database import initialize_database
from agrointel.document_storage import attach_report_document, attach_report_revision
from agrointel.services import (
    ensure_default_organization, create_sample, create_laboratory, create_report,
    link_report_sample, review_report_sample, add_lab_result,
)


class InterfaceDefaultTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"AGROINTEL_DATA_DIR": self.tmp.name})
        self.env.start()
        initialize_database()
        self.org = ensure_default_organization()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def open_page(self, page):
        app = AppTest.from_file(str(ROOT / "app_novo.py")).run()
        self.assertFalse(app.exception)
        app.radio[0].set_value(page).run()
        self.assertFalse(app.exception)
        return app

    def test_sample_depths_start_empty_and_remain_independent(self):
        app = self.open_page("Amostras")
        values = {item.label: item.value for item in app.number_input}
        self.assertIsNone(values["Profundidade inicial (cm)"])
        self.assertIsNone(values["Profundidade final (cm)"])

    def test_property_state_starts_empty(self):
        app = self.open_page("Propriedades")
        value = next(item.value for item in app.text_input if item.label == "UF")
        self.assertEqual(value, "")

    def test_technical_source_year_starts_empty(self):
        app = self.open_page("Catálogo técnico")
        value = next(item.value for item in app.number_input if item.label == "Ano de publicação")
        self.assertIsNone(value)

    def test_report_documents_are_loaded_only_after_explicit_download_action(self):
        from agrointel.document_storage import read_report_revision_document
        sample = create_sample(self.org, "LAZY-DOC-SAMPLE")
        lab = create_laboratory(self.org, "Laboratório fictício")
        report = create_report(self.org, "LAZY-DOC-REPORT", lab)
        attach_report_document(self.org, report, "original.pdf", b"%PDF-1.7\\noriginal")
        attach_report_revision(
            self.org, report, "revisao.pdf", b"%PDF-1.7\\nrevisao",
            "administrative_correction", "Correção administrativa fictícia",
        )
        with patch("agrointel.document_storage.read_report_document", side_effect=AssertionError("leitura antecipada")):
            with patch("agrointel.document_storage.read_report_revision_document", side_effect=AssertionError("leitura antecipada")):
                app = self.open_page("Laudos laboratoriais")
        self.assertFalse(app.exception)
        self.assertTrue(any("Preparar download" in item.label for item in app.button))

    def test_lab_result_review_requires_explicit_choice(self):
        sample = create_sample(self.org, "M02-SAMPLE")
        lab = create_laboratory(self.org, "Laboratório fictício")
        report = create_report(self.org, "M02-REPORT", lab)
        link_report_sample(self.org, report, sample, "PONTO 01")
        review_report_sample(self.org, report, sample, True, "Responsável fictício")
        add_lab_result(self.org, report, sample, "pH", "5,2")
        app = self.open_page("Laudos laboratoriais")
        choice = next(item.value for item in app.selectbox if item.label == "Conferência")
        self.assertEqual(choice, "Selecione...")


if __name__ == "__main__":
    unittest.main()
