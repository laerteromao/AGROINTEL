import os
import tempfile
import unittest
from pathlib import Path

sys_path = str(Path(__file__).resolve().parents[1] / "src")
import sys
sys.path.insert(0, sys_path)

from agrointel.database import initialize_database, transaction
from agrointel.services import (
    ensure_default_organization, create_sample, create_report, create_laboratory,
    link_report_sample, review_report_sample, add_lab_result,
)
from agrointel.document_storage import attach_report_document, attach_report_revision


class SecondAuditRegressionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["AGROINTEL_DATA_DIR"] = self.tmp.name
        initialize_database()
        self.org = ensure_default_organization()

    def tearDown(self):
        os.environ.pop("AGROINTEL_DATA_DIR", None)
        self.tmp.cleanup()

    def _report_with_confirmed_sample(self, code="R-ADMIN"):
        sample = create_sample(self.org, "S-" + code)
        laboratory = create_laboratory(self.org, "Laboratório fictício")
        report = create_report(self.org, code, laboratory)
        attach_report_document(self.org, report, "original.pdf", b"%PDF-1.4\noriginal")
        link_report_sample(self.org, report, sample, "PONTO 01")
        review_report_sample(self.org, report, sample, True, "Operador fictício")
        return report, sample

    def test_administrative_document_correction_keeps_confirmed_sample_link_current(self):
        report, sample = self._report_with_confirmed_sample()
        attach_report_revision(
            self.org, report, "corrigido.pdf", b"%PDF-1.4\nadministrative",
            "administrative_correction", "Correção administrativa do documento",
        )

        with transaction() as db:
            current = db.execute(
                "SELECT id FROM report_revisions WHERE report_id=? AND is_current=1",
                (report,),
            ).fetchone()["id"]
            link = db.execute(
                "SELECT report_revision_id,link_status FROM report_samples WHERE report_id=? AND sample_id=?",
                (report, sample),
            ).fetchone()

        self.assertEqual(link["report_revision_id"], current)
        self.assertEqual(link["link_status"], "confirmed")
        result_id = add_lab_result(
            self.org, report, sample, "Parâmetro fictício", "1,25", "unidade fictícia"
        )
        self.assertTrue(result_id)


    def test_superseded_results_do_not_block_rejecting_new_revision_link(self):
        report, sample = self._report_with_confirmed_sample("R-OFFICIAL")
        attach_report_revision(
            self.org, report, "retificado.pdf", b"%PDF-1.4\\nofficial",
            "official_correction", "Retificação oficial", "Operador fictício",
        )
        link_report_sample(self.org, report, sample, "PONTO 01")
        review_report_sample(self.org, report, sample, True, "Operador fictício")

        review_report_sample(self.org, report, sample, False, "Operador fictício")

        with transaction() as db:
            status = db.execute(
                "SELECT link_status FROM report_samples WHERE report_id=? AND sample_id=?",
                (report, sample),
            ).fetchone()["link_status"]
        self.assertEqual(status, "rejected")


    def _accepted_result_with_approved_derived(self, code):
        from agrointel.services import (
            review_lab_result, close_report_review, create_technical_source,
            verify_technical_source, create_catalog_item, create_analytical_method,
            set_catalog_item_status, create_analytical_compatibility,
            review_analytical_compatibility, create_lab_result_catalog_link,
            review_lab_result_catalog_link, create_lab_result_normalization,
            review_lab_result_normalization,
        )
        sample = create_sample(self.org, "S-" + code)
        report = create_report(self.org, code)
        link = link_report_sample(self.org, report, sample, "PONTO 01")
        review_report_sample(self.org, report, sample, True, "Operador fictício")
        result = add_lab_result(
            self.org, report, sample, "Parâmetro fictício", "5,4", "1"
        )
        review_lab_result(self.org, result, "accepted", reviewer_label="Operador fictício")
        close_report_review(self.org, report, True, "Conferência fictícia", reviewer_label="Operador fictício")

        source = create_technical_source("Fonte técnica fictícia " + code)
        verify_technical_source(source, "under_review", "Revisor fictício", "Recebida para análise")
        verify_technical_source(source, "verified", "Revisor fictício", "Fonte conferida para teste")
        matrix = create_catalog_item("matrices", "MAT-" + code, "Matriz fictícia")
        parameter = create_catalog_item(
            "parameters", "PAR-" + code, "Parâmetro fictício", dimension="dimensionless"
        )
        unit = create_catalog_item(
            "measurement_units", "UNIT-" + code, "1",
            dimension="dimensionless", unit_name="adimensional"
        )
        method = create_analytical_method("MET-" + code, "Método fictício", source)
        for table, item in (
            ("matrices", matrix), ("parameters", parameter),
            ("measurement_units", unit), ("analytical_methods", method),
        ):
            set_catalog_item_status(table, item, "under_review", "Revisor fictício", "Encaminhado")
            set_catalog_item_status(table, item, "approved", "Revisor fictício", "Aprovado para teste")
        compatibility = create_analytical_compatibility(
            matrix, parameter, method, unit, source_id=source
        )
        review_analytical_compatibility(
            compatibility, True, "Revisor fictício", "Compatibilidade aprovada para teste"
        )
        catalog_link = create_lab_result_catalog_link(
            self.org, result, compatibility, "Associação fictícia"
        )
        review_lab_result_catalog_link(
            self.org, catalog_link, True, "Revisor fictício", "Aprovada para teste"
        )
        normalization = create_lab_result_normalization(
            self.org, result, catalog_link, "Normalização fictícia"
        )
        review_lab_result_normalization(
            self.org, normalization, True, "Revisor fictício", "Aprovada para teste"
        )
        return report, result, source, catalog_link, normalization

    def test_reopening_report_supersedes_approved_catalog_derivatives(self):
        from agrointel.services import reopen_report_review
        report, result, source, catalog_link, normalization = self._accepted_result_with_approved_derived("R-REOPEN-DERIVED")

        reopen_report_review(self.org, report, "Operador fictício", "Revisão de valores")

        with transaction() as db:
            link_status = db.execute(
                "SELECT status FROM lab_result_catalog_links WHERE id=?", (catalog_link,)
            ).fetchone()["status"]
            normalization_status = db.execute(
                "SELECT status FROM lab_result_normalizations WHERE id=?", (normalization,)
            ).fetchone()["status"]
        self.assertEqual(link_status, "superseded")
        self.assertEqual(normalization_status, "superseded")

    def test_revoking_verified_source_supersedes_approved_derived_records(self):
        from agrointel.services import verify_technical_source
        report, result, source, catalog_link, normalization = self._accepted_result_with_approved_derived("R-REVOKE-SOURCE")

        verify_technical_source(
            source, "rejected", "Revisor fictício", "Fonte revogada no teste"
        )

        with transaction() as db:
            link_status = db.execute(
                "SELECT status FROM lab_result_catalog_links WHERE id=?", (catalog_link,)
            ).fetchone()["status"]
            normalization_status = db.execute(
                "SELECT status FROM lab_result_normalizations WHERE id=?", (normalization,)
            ).fetchone()["status"]
        self.assertEqual(link_status, "superseded")
        self.assertEqual(normalization_status, "superseded")


    def test_accepted_report_requires_result_for_each_confirmed_sample(self):
        from agrointel.services import review_lab_result, close_report_review
        first = create_sample(self.org, "S-M01-A")
        second = create_sample(self.org, "S-M01-B")
        report = create_report(self.org, "R-M01")
        link_report_sample(self.org, report, first, "PONTO 01")
        link_report_sample(self.org, report, second, "PONTO 02")
        review_report_sample(self.org, report, first, True, "Operador fictício")
        review_report_sample(self.org, report, second, True, "Operador fictício")
        result = add_lab_result(self.org, report, first, "Parâmetro fictício", "5,4", "1")
        review_lab_result(self.org, result, "accepted", reviewer_label="Operador fictício")

        with self.assertRaises(ValueError):
            close_report_review(
                self.org, report, True, "Há amostra confirmada sem resultado",
                reviewer_label="Operador fictício",
            )

    def test_replace_cannot_bypass_immutable_audit_event_trigger(self):
        from sqlite3 import IntegrityError
        create_sample(self.org, "S-REPLACE-AUDIT")
        with transaction() as db:
            event = db.execute(
                "SELECT id,organization_id,entity_type,entity_id,action,reason,occurred_at,"
                "actor_label,before_json,after_json FROM audit_events ORDER BY rowid DESC LIMIT 1"
            ).fetchone()
            with self.assertRaises(IntegrityError):
                db.execute(
                    """INSERT OR REPLACE INTO audit_events(
                       id,organization_id,entity_type,entity_id,action,reason,occurred_at,
                       actor_label,before_json,after_json)
                       VALUES(?,?,?,?,?,?,?,?,?,?)""",
                    tuple(event),
                )

    def test_decision_radios_do_not_default_to_approval(self):
        app_source = (Path(__file__).resolve().parents[1] / "app_novo.py").read_text(encoding="utf-8")
        self.assertIn('st.radio("Decisão",["Selecione...","Aprovar associação","Rejeitar associação"]', app_source)
        self.assertIn('st.radio("Decisão",["Selecione...","Aprovar normalização","Rejeitar normalização"]', app_source)
        self.assertIn('st.radio("Decisão",["Selecione...","Aprovar","Rejeitar"]', app_source)


    def test_master_data_edits_and_archives_require_reason_and_write_audit(self):
        from agrointel.services import (
            create_property, create_field, create_laboratory,
            update_property, archive_property, update_field, archive_field,
            update_sample, archive_sample, update_laboratory, archive_laboratory,
        )
        property_id = create_property(self.org, "Fazenda de teste")
        field_id = create_field(self.org, property_id, "T01")
        sample_id = create_sample(self.org, "S-MAINT", field_ids=[field_id])
        laboratory_id = create_laboratory(self.org, "Laboratório inicial")

        update_property(
            self.org, property_id, "Fazenda revisada", "Canarana", "MT", 100,
            actor_label="Operador fictício", reason="Correção cadastral",
        )
        update_field(
            self.org, field_id, "T-01", "Talhão revisado", 25, "Soja", "Plantio direto",
            actor_label="Operador fictício", reason="Atualização cadastral",
        )
        update_sample(
            self.org, sample_id, "S-MAINT-REV", "2026-12-20", 0, 20,
            "Acompanhamento", "Dados fictícios",
            actor_label="Operador fictício", reason="Correção da identificação",
        )
        update_laboratory(
            self.org, laboratory_id, "Laboratório revisado",
            actor_label="Operador fictício", reason="Correção do nome",
        )
        archive_field(self.org, field_id, "Operador fictício", "Talhão encerrado")
        archive_property(self.org, property_id, "Operador fictício", "Propriedade encerrada")
        archive_sample(self.org, sample_id, "Operador fictício", "Amostra arquivada")
        archive_laboratory(self.org, laboratory_id, "Operador fictício", "Laboratório arquivado")

        with transaction() as db:
            statuses = {
                "property": db.execute("SELECT status FROM properties WHERE id=?", (property_id,)).fetchone()[0],
                "field": db.execute("SELECT status FROM fields WHERE id=?", (field_id,)).fetchone()[0],
                "sample": db.execute("SELECT status FROM samples WHERE id=?", (sample_id,)).fetchone()[0],
                "laboratory": db.execute("SELECT status FROM laboratories WHERE id=?", (laboratory_id,)).fetchone()[0],
            }
            events = db.execute(
                "SELECT COUNT(*) FROM audit_events WHERE actor_label='Operador fictício' "
                "AND action IN ('updated','archived')"
            ).fetchone()[0]
        self.assertEqual(set(statuses.values()), {"archived"})
        self.assertGreaterEqual(events, 8)

    def test_archived_sample_cannot_be_linked_to_a_new_report(self):
        from agrointel.services import archive_sample
        sample = create_sample(self.org, "S-ARCHIVED-LINK")
        archive_sample(self.org, sample, "Operador fictício", "Amostra arquivada")
        report = create_report(self.org, "R-ARCHIVED-SAMPLE")
        with self.assertRaises(ValueError):
            link_report_sample(self.org, report, sample, "PONTO 01")


if __name__ == "__main__":
    unittest.main()
