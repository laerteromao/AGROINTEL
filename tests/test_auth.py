"""Testes de autenticação local, bloqueio e autorização de contas."""
import os
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


class AuthenticationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="agrointel-auth-test-")
        self.env = patch.dict(os.environ, {"AGROINTEL_DATA_DIR": self.temp.name})
        self.env.start()
        from agrointel.database import initialize_database
        from agrointel.auth import create_initial_admin
        initialize_database()
        self.admin_id = create_initial_admin(
            "admin.local", "Administrador de teste",
            "SenhaForte2026!", "SenhaForte2026!",
        )

    def tearDown(self):
        self.env.stop()
        self.temp.cleanup()

    def test_password_hash_is_salted_and_not_plaintext(self):
        from agrointel.database import transaction
        with transaction() as db:
            row = db.execute("SELECT password_hash FROM users WHERE id=?", (self.admin_id,)).fetchone()
        self.assertNotIn("SenhaForte2026!", row["password_hash"])
        self.assertTrue(row["password_hash"].startswith("pbkdf2_sha256$600000$"))

    def test_login_success_and_failure_are_audited(self):
        from agrointel.auth import authenticate
        from agrointel.database import transaction
        user, error = authenticate("ADMIN.LOCAL", "SenhaForte2026!")
        self.assertIsNone(error)
        self.assertEqual(user["id"], self.admin_id)
        user, error = authenticate("admin.local", "senha-incorreta")
        self.assertIsNone(user)
        self.assertIn("inválidos", error)
        with transaction() as db:
            events = [x["event_type"] for x in db.execute(
                "SELECT event_type FROM auth_events ORDER BY occurred_at,id"
            ).fetchall()]
        self.assertIn("login_success", events)
        self.assertIn("login_failed", events)

    def test_successful_login_resets_recent_failure_counter(self):
        from agrointel.auth import authenticate
        for _ in range(4):
            authenticate("admin.local", "senha-errada")
        user, error = authenticate("admin.local", "SenhaForte2026!")
        self.assertIsNone(error)
        self.assertIsNotNone(user)
        for _ in range(4):
            user, error = authenticate("admin.local", "senha-errada")
            self.assertIsNone(user)
        user, error = authenticate("admin.local", "SenhaForte2026!")
        self.assertIsNone(error)
        self.assertEqual(user["id"], self.admin_id)

    def test_five_failed_attempts_lock_username_for_fifteen_minutes(self):
        from agrointel.auth import authenticate
        for _ in range(5):
            user, error = authenticate("admin.local", "senha-errada")
            self.assertIsNone(user)
        user, error = authenticate("admin.local", "SenhaForte2026!")
        self.assertIsNone(user)
        self.assertIn("15 minutos", error)

    def test_only_admin_can_create_non_admin_accounts(self):
        from agrointel.auth import authenticate, create_user
        from agrointel.database import transaction
        assistant_id = create_user(
            self.admin_id, "campo.01", "Auxiliar", "CampoSeguro2026!", "field_assistant"
        )
        with self.assertRaises(PermissionError):
            create_user(assistant_id, "novo.01", "Novo", "NovaSenha2026!", "data_entry")
        with transaction() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM users").fetchone()[0], 2)
            self.assertEqual(db.execute("SELECT must_change_password FROM users WHERE id=?", (assistant_id,)).fetchone()[0], 1)

    def test_disabled_account_cannot_authenticate_and_self_disable_is_blocked(self):
        from agrointel.auth import create_user, set_user_status, authenticate
        assistant_id = create_user(
            self.admin_id, "operador.01", "Operador", "OperadorSeguro2026!", "data_entry"
        )
        with self.assertRaises(ValueError):
            set_user_status(self.admin_id, self.admin_id, False)
        set_user_status(self.admin_id, assistant_id, False)
        user, error = authenticate("operador.01", "OperadorSeguro2026!")
        self.assertIsNone(user)
        self.assertIn("desativada", error)

    def test_last_active_admin_cannot_be_demoted_or_disabled(self):
        from agrointel.database import transaction
        with transaction() as db:
            with self.assertRaises(Exception):
                db.execute("UPDATE users SET role='consultant' WHERE id=?", (self.admin_id,))
            with self.assertRaises(Exception):
                db.execute("UPDATE users SET status='disabled' WHERE id=?", (self.admin_id,))

    def test_password_change_requires_current_password_and_strong_new_password(self):
        from agrointel.auth import authenticate, change_password
        with self.assertRaises(ValueError):
            change_password(self.admin_id, "errada", "OutraSenha2026!", "OutraSenha2026!")
        change_password(self.admin_id, "SenhaForte2026!", "NovaSenhaForte2026!", "NovaSenhaForte2026!")
        user, error = authenticate("admin.local", "NovaSenhaForte2026!")
        self.assertIsNone(error)
        self.assertEqual(user["id"], self.admin_id)

    def test_weak_password_is_rejected(self):
        from agrointel.auth import create_user
        with self.assertRaises(ValueError):
            create_user(self.admin_id, "fraco.01", "Conta fraca", "curta1", "data_entry")

    def test_migrates_schema_v13_to_v16(self):
        import sqlite3
        from pathlib import Path
        from agrointel.database import initialize_database
        legacy_dir = tempfile.TemporaryDirectory(prefix="agrointel-v13-migration-")
        try:
            legacy_path = Path(legacy_dir.name) / "agrointel_mvp.db"
            with sqlite3.connect(legacy_path) as legacy:
                legacy.execute("CREATE TABLE organizations(id TEXT PRIMARY KEY)")
                legacy.execute(
                    """CREATE TABLE audit_events(
                       id TEXT PRIMARY KEY, organization_id TEXT NOT NULL,
                       entity_type TEXT NOT NULL, entity_id TEXT NOT NULL,
                       action TEXT NOT NULL, reason TEXT,
                       occurred_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"""
                )
                legacy.execute("PRAGMA user_version=13")
            with patch.dict(os.environ, {"AGROINTEL_DATA_DIR": legacy_dir.name}):
                initialize_database()
                from agrointel.database import transaction
                with transaction() as db:
                    self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 16)
                    names = {row[0] for row in db.execute(
                        "SELECT name FROM sqlite_master WHERE type='table'"
                    )}
                    self.assertIn("users", names)
                    self.assertIn("auth_events", names)
        finally:
            legacy_dir.cleanup()

    def test_initial_admin_cannot_be_created_twice(self):
        from agrointel.auth import create_initial_admin
        with self.assertRaises(ValueError):
            create_initial_admin("outro.admin", "Outro", "OutraSenha2026!", "OutraSenha2026!")

    def test_authentication_history_is_append_only(self):
        from agrointel.database import transaction
        with transaction() as db:
            event_id = db.execute("SELECT id FROM auth_events LIMIT 1").fetchone()["id"]
            with self.assertRaises(Exception):
                db.execute("UPDATE auth_events SET details='alterado' WHERE id=?", (event_id,))
            with self.assertRaises(Exception):
                db.execute("DELETE FROM auth_events WHERE id=?", (event_id,))


if __name__ == "__main__":
    unittest.main()
