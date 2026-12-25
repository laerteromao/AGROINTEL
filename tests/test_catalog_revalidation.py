"""Revalidação de fontes, itens e vigência em cada etapa de associação."""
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
    create_catalog_item, set_catalog_item_status, create_analytical_method,
    create_analytical_compatibility, review_analytical_compatibility,
    create_laboratory, create_report, create_sample, link_report_sample,
    review_report_sample, add_lab_result, review_lab_result, close_report_review,
    create_lab_result_catalog_link, review_lab_result_catalog_link,
    create_lab_result_normalization, review_lab_result_normalization,
)


class CatalogRevalidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"AGROINTEL_DATA_DIR": self.tmp.name})
        self.env.start()
        database.initialize_database()
        self.org = ensure_default_organization()
        self.reviewer = "Revisor fictício"
        self.source = create_technical_source("Fonte técnica de teste")
        verify_technical_source(self.source, "verified", self.reviewer, "Fonte conferida")
        self.matrix = self._approve("matrices", create_catalog_item("matrices", "SOIL", "Solo"))
        self.parameter = self._approve("parameters", create_catalog_item("parameters", "PH", "pH", dimension="dimensionless"))
        self.unit = self._approve("measurement_units", create_catalog_item(
            "measurement_units", "UNITLESS", "1", dimension="dimensionless", unit_name="adimensional"
        ))
        self.method = create_analytical_method("M-PH", "Método pH", self.source)
        self._approve("analytical_methods", self.method)
        self.compatibility = create_analytical_compatibility(
            self.matrix, self.parameter, self.method, self.unit, source_id=self.source
        )
        review_analytical_compatibility(
            self.compatibility, True, self.reviewer, "Compatibilidade aprovada"
        )
        laboratory = create_laboratory(self.org, "Laboratório fictício")
        report = create_report(self.org, "REVALIDATION-REPORT", laboratory)
        self.results = []
        for number in range(1, 5):
            sample = create_sample(self.org, f"REVALIDATION-S{number}")
            link_report_sample(self.org, report, sample, f"LAB-{number}")
            review_report_sample(self.org, report, sample, True, self.reviewer)
            result = add_lab_result(self.org, report, sample, "pH", "5,2")
            review_lab_result(self.org, result, "accepted", reviewer_label=self.reviewer)
            self.results.append(result)
        close_report_review(self.org, report, True, "Laudo conferido", reviewer_label=self.reviewer)
        self.report = report
        self.pending_link = create_lab_result_catalog_link(
            self.org, self.results[0], self.compatibility, "Proposta pendente"
        )
        self.approved_link = create_lab_result_catalog_link(
            self.org, self.results[1], self.compatibility, "Proposta a aprovar"
        )
        review_lab_result_catalog_link(
            self.org, self.approved_link, True, self.reviewer, "Associação aprovada"
        )
        self.normalization = create_lab_result_normalization(
            self.org, self.results[1], self.approved_link, "Normalização de teste"
        )
        self.approved_link_without_normalization = create_lab_result_catalog_link(
            self.org, self.results[2], self.compatibility, "Segunda associação aprovada"
        )
        review_lab_result_catalog_link(
            self.org, self.approved_link_without_normalization, True, self.reviewer,
            "Segunda associação aprovada"
        )

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def _approve(self, table, item):
        set_catalog_item_status(table, item, "under_review", self.reviewer, "Encaminhado")
        set_catalog_item_status(table, item, "approved", self.reviewer, "Aprovado")
        return item

    def test_revoked_source_blocks_new_links_and_pending_link_approval(self):
        verify_technical_source(self.source, "rejected", self.reviewer, "Fonte revogada")
        with self.assertRaises(ValueError):
            create_lab_result_catalog_link(
                self.org, self.results[3], self.compatibility, "Nova associação"
            )
        with self.assertRaises(ValueError):
            review_lab_result_catalog_link(
                self.org, self.pending_link, True, self.reviewer, "Tentativa após revogação"
            )

    def test_revoked_source_blocks_new_and_pending_normalization(self):
        verify_technical_source(self.source, "rejected", self.reviewer, "Fonte revogada")
        with self.assertRaises(ValueError):
            create_lab_result_normalization(
                self.org, self.results[2], self.approved_link_without_normalization, "Tentativa após revogação"
            )
        with self.assertRaises(ValueError):
            review_lab_result_normalization(
                self.org, self.normalization, True, self.reviewer, "Tentativa após revogação"
            )

    def test_suspended_parameter_blocks_catalog_link(self):
        set_catalog_item_status(
            "parameters", self.parameter, "suspended", self.reviewer, "Parâmetro suspenso"
        )
        with self.assertRaises(ValueError):
            create_lab_result_catalog_link(
                self.org, self.results[2], self.compatibility, "Nova associação"
            )


if __name__ == "__main__":
    unittest.main()
