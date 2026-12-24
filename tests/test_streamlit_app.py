"""Testa renderização da tela de catálogo em Streamlit com banco isolado."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


class StreamlitCatalogPageTests(unittest.TestCase):


    def test_first_run_requires_explicit_admin_setup(self):
        with tempfile.TemporaryDirectory(prefix="agrointel-first-run-test-") as data_dir:
            with patch.dict(os.environ, {"AGROINTEL_DATA_DIR": data_dir}):
                app = AppTest.from_file(str(ROOT / "app_novo.py"), default_timeout=30)
                app.run()
                self.assertEqual(len(app.exception), 0, str(app.exception))
                self.assertEqual(len(app.get("text_input")), 4)
                self.assertFalse(any(x.key=="login_username" for x in app.text_input))
                app.text_input(key="setup_display_name").set_value("Primeiro administrador")
                app.text_input(key="setup_username").set_value("primeiro.admin")
                app.text_input(key="setup_password").set_value("PrimeiroAdmin2026!Safe")
                app.text_input(key="setup_password_confirm").set_value("PrimeiroAdmin2026!Safe")
                app.button(key="setup_admin_submit").click().run()
                self.assertEqual(len(app.exception), 0, str(app.exception))
                app.text_input(key="login_username").set_value("primeiro.admin")
                app.text_input(key="login_password").set_value("PrimeiroAdmin2026!Safe")
                app.button(key="login_submit").click().run()
                self.assertEqual(len(app.exception), 0, str(app.exception))
                self.assertTrue(any("Painel" in str(x.label) for x in app.sidebar.radio))

    def test_field_assistant_cannot_access_catalog_or_backup(self):
        with tempfile.TemporaryDirectory(prefix="agrointel-role-test-") as data_dir:
            with patch.dict(os.environ, {"AGROINTEL_DATA_DIR": data_dir}):
                import sys
                sys.path.insert(0, str(ROOT / "src"))
                from agrointel.database import initialize_database
                from agrointel.auth import create_initial_admin, create_user
                initialize_database()
                admin_id = create_initial_admin(
                    "admin.role", "Admin", "RoleAdmin2026!Safe", "RoleAdmin2026!Safe"
                )
                create_user(
                    admin_id, "campo.role", "Auxiliar", "CampoRole2026!Safe", "field_assistant"
                )
                app = AppTest.from_file(str(ROOT / "app_novo.py"), default_timeout=30)
                app.run()
                app.text_input(key="login_username").set_value("campo.role")
                app.text_input(key="login_password").set_value("CampoRole2026!Safe")
                app.button(key="login_submit").click().run()
                self.assertEqual(len(app.exception), 0, str(app.exception))
                app.text_input(key="forced_password_current").set_value("CampoRole2026!Safe")
                app.text_input(key="forced_password_new").set_value("CampoRole2026!SafeChanged")
                app.text_input(key="forced_password_confirm").set_value("CampoRole2026!SafeChanged")
                app.button(key="forced_password_submit").click().run()
                self.assertEqual(len(app.exception), 0, str(app.exception))
                available = list(app.sidebar.radio[0].options)
                self.assertIn("Amostras", available)
                self.assertNotIn("Catálogo técnico", available)
                self.assertNotIn("Backup e restauração", available)
                self.assertNotIn("Usuários e acesso", available)


    def test_data_entry_cannot_review_report_links_or_close_reports(self):
        with tempfile.TemporaryDirectory(prefix="agrointel-data-entry-test-") as data_dir:
            with patch.dict(os.environ, {"AGROINTEL_DATA_DIR": data_dir}):
                import sys
                sys.path.insert(0, str(ROOT / "src"))
                from agrointel.database import initialize_database
                from agrointel.auth import create_initial_admin, create_user
                from agrointel.services import ensure_default_organization, create_sample, create_report, link_report_sample
                initialize_database()
                org = ensure_default_organization()
                admin_id = create_initial_admin(
                    "admin.entry", "Admin", "EntryAdmin2026!Safe", "EntryAdmin2026!Safe"
                )
                create_user(
                    admin_id, "operador.entry", "Operador de dados",
                    "EntryOperator2026!Safe", "data_entry"
                )
                sample_id = create_sample(org, "S-ENTRY")
                report_id = create_report(org, "R-ENTRY")
                link_report_sample(org, report_id, sample_id, "LAB-S-ENTRY")
                app = AppTest.from_file(str(ROOT / "app_novo.py"), default_timeout=30)
                app.run()
                app.text_input(key="login_username").set_value("operador.entry")
                app.text_input(key="login_password").set_value("EntryOperator2026!Safe")
                app.button(key="login_submit").click().run()
                self.assertEqual(len(app.exception), 0, str(app.exception))
                app.text_input(key="forced_password_current").set_value("EntryOperator2026!Safe")
                app.text_input(key="forced_password_new").set_value("EntryOperator2026!SafeChanged")
                app.text_input(key="forced_password_confirm").set_value("EntryOperator2026!SafeChanged")
                app.button(key="forced_password_submit").click().run()
                self.assertEqual(len(app.exception), 0, str(app.exception))
                app.sidebar.radio[0].set_value("Laudos laboratoriais").run()
                self.assertEqual(len(app.exception), 0, str(app.exception))
                labels=[str(button.label) for button in app.get("button")]
                self.assertNotIn("Confirmar vínculo", labels)
                self.assertNotIn("Rejeitar vínculo", labels)
                self.assertNotIn("Encerrar laudo como aceito", labels)
                self.assertNotIn("Encerrar laudo como rejeitado", labels)

    def test_catalog_page_renders_versioning_audit_and_export_controls(self):
        with tempfile.TemporaryDirectory(prefix="agrointel-app-test-") as data_dir:
            with patch.dict(os.environ, {"AGROINTEL_DATA_DIR": data_dir}):
                import sys
                sys.path.insert(0, str(ROOT / "src"))
                from agrointel import database
                from agrointel.services import (
                    ensure_default_organization, create_technical_source,
                    verify_technical_source, create_catalog_item,
                    create_analytical_method, set_catalog_item_status,
                    create_analytical_compatibility, review_analytical_compatibility,
                )

                database.initialize_database()
                ensure_default_organization()
                from agrointel.auth import create_initial_admin
                create_initial_admin("ui.admin","Administrador de interface","UiAdmin2026!Safe","UiAdmin2026!Safe")
                source = create_technical_source("Fonte fictícia para teste de interface")
                verify_technical_source(
                    source, "verified", "Revisor teste",
                    "Fonte sintética criada exclusivamente para teste automatizado",
                )
                matrix = create_catalog_item("matrices", "UI-MAT", "Matriz fictícia")
                parameter = create_catalog_item(
                    "parameters", "UI-PAR", "Parâmetro fictício",
                    dimension="dimensionless",
                )
                unit = create_catalog_item(
                    "measurement_units", "UI-UNIT", "1",
                    dimension="dimensionless", unit_name="adimensional",
                )
                method = create_analytical_method("UI-MET", "Método fictício", source)
                for table, item in (
                    ("matrices", matrix), ("parameters", parameter),
                    ("measurement_units", unit), ("analytical_methods", method),
                ):
                    set_catalog_item_status(
                        table, item, "approved", "Revisor teste",
                        "Aprovação sintética para renderização da interface",
                    )
                compatibility = create_analytical_compatibility(
                    matrix, parameter, method, unit, source_id=source,
                    conditions="Condição fictícia de teste",
                )
                create_catalog_item("matrices", "UI-DRAFT", "Matriz em rascunho")
                review_analytical_compatibility(
                    compatibility, True, "Revisor teste",
                    "Compatibilidade sintética criada somente para teste",
                )

                app = AppTest.from_file(str(ROOT / "app_novo.py"), default_timeout=30)
                app.run()
                self.assertEqual(len(app.exception), 0, str(app.exception))
                app.text_input(key="login_username").set_value("ui.admin")
                app.text_input(key="login_password").set_value("UiAdmin2026!Safe")
                app.button(key="login_submit").click().run()
                self.assertEqual(len(app.exception), 0, str(app.exception))
                app.sidebar.radio[0].set_value("Catálogo técnico").run()
                self.assertEqual(len(app.exception), 0, str(app.exception))
                reviewer_controls=[x for x in app.text_input if "Revisor autenticado" in x.label]
                self.assertTrue(reviewer_controls)
                self.assertTrue(all(x.disabled for x in reviewer_controls))
                self.assertTrue(all(x.value=="Administrador de interface" for x in reviewer_controls))
                self.assertTrue(any(
                    "Exportar trilha de auditoria" in str(button.label)
                    for button in app.get("download_button")
                ))
                self.assertTrue(any(
                    "Criar nova versão" in str(button.label)
                    for button in app.get("button")
                ))
                self.assertTrue(any(
                    "Suspender compatibilidade aprovada" in str(button.label)
                    for button in app.get("form_submit_button")
                ))
                self.assertTrue(any(
                    "Criar sucessora da compatibilidade" in str(button.label)
                    for button in app.get("button")
                ))
                self.assertTrue(any(
                    "Criar nova versão do método" in str(button.label)
                    for button in app.get("button")
                ))
                app.sidebar.radio[0].set_value("Integridade do banco").run()
                self.assertEqual(len(app.exception), 0, str(app.exception))
                self.assertTrue(any(
                    "Exportar auditoria operacional JSON" in str(button.label)
                    for button in app.get("download_button")
                ))


if __name__ == "__main__":
    unittest.main()
