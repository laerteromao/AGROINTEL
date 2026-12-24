"""Autenticação local e controle de contas do AGROINTEL Soil.

O módulo não oferece autenticação de rede, MFA ou isolamento multi-organização.
"""
import hashlib
import hmac
import re
import secrets
from uuid import uuid4

from .database import transaction

PBKDF2_ITERATIONS = 600_000
ROLES = {
    "administrator": "Administrador",
    "responsible_technician": "Responsável técnico",
    "consultant": "Consultor",
    "field_assistant": "Auxiliar de campo",
    "data_entry": "Operador de dados",
}


def _username(value):
    value = (value or "").strip().lower()
    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{2,39}", value):
        raise ValueError("O usuário deve ter de 3 a 40 caracteres: letras sem acento, números, ponto, hífen ou sublinhado.")
    return value


def _validate_password(password, username=None):
    if not isinstance(password, str) or len(password) < 12:
        raise ValueError("A senha deve ter pelo menos 12 caracteres.")
    if len(password) > 256:
        raise ValueError("A senha excede o limite permitido.")
    if not any(ch.isalpha() for ch in password) or not any(ch.isdigit() for ch in password):
        raise ValueError("Use pelo menos uma letra e um número na senha.")
    if username and username.lower() in password.lower():
        raise ValueError("A senha não deve conter o nome de usuário.")


def _hash_password(password):
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return "pbkdf2_sha256$" + str(PBKDF2_ITERATIONS) + "$" + salt.hex() + "$" + digest.hex()


_DUMMY_HASH = _hash_password(secrets.token_urlsafe(32))


def _verify_password(password, encoded):
    try:
        algorithm, rounds, salt_hex, digest_hex = encoded.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        rounds = int(rounds)
        if rounds < 100_000 or rounds > 2_000_000:
            return False
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, rounds)
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError, AttributeError):
        return False


def _event(db, user_id, username_key, event_type, details=None):
    db.execute(
        "INSERT INTO auth_events(id,user_id,username_key,event_type,details) VALUES(?,?,?,?,?)",
        (str(uuid4()), user_id, username_key, event_type, details),
    )


def auth_status():
    with transaction() as db:
        row = db.execute("SELECT COUNT(*) AS total FROM users").fetchone()
        return {"users_exist": row["total"] > 0, "user_count": row["total"]}


def create_initial_admin(username, display_name, password, confirmation):
    username = _username(username)
    display_name = (display_name or "").strip()
    if not display_name or len(display_name) > 100:
        raise ValueError("Informe um nome de exibição válido.")
    if password != confirmation:
        raise ValueError("As senhas não coincidem.")
    _validate_password(password, username)
    password_hash = _hash_password(password)
    user_id = str(uuid4())
    with transaction() as db:
        if db.execute("SELECT 1 FROM users LIMIT 1").fetchone():
            raise ValueError("A configuração inicial já foi concluída. Entre com uma conta administradora.")
        db.execute(
            "INSERT INTO users(id,username,display_name,password_hash,role) VALUES(?,?,?,?, 'administrator')",
            (user_id, username, display_name, password_hash),
        )
        _event(db, user_id, username, "first_admin_created", "Conta administradora inicial criada.")
    return user_id


def authenticate(username, password):
    username_key = (username or "").strip().lower()[:40] or "<empty>"
    with transaction() as db:
        failed = db.execute(
            """SELECT COUNT(*) AS total FROM auth_events
               WHERE username_key=? AND event_type='login_failed'
               AND occurred_at >= datetime('now','-15 minutes')
               AND occurred_at > COALESCE(
                   (SELECT MAX(occurred_at) FROM auth_events
                    WHERE username_key=? AND event_type='login_success'),
                   '0001-01-01 00:00:00'
               )""",
            (username_key, username_key),
        ).fetchone()["total"]
        if failed >= 5:
            _event(db, None, username_key, "login_failed", "Tentativa durante bloqueio temporário.")
            return None, "Muitas tentativas. Aguarde 15 minutos antes de tentar novamente."
        row = db.execute(
            "SELECT * FROM users WHERE username=? COLLATE NOCASE", (username_key,)
        ).fetchone()
        valid = _verify_password(password or "", row["password_hash"] if row else _DUMMY_HASH)
        if not row or not valid or row["status"] != "active":
            _event(db, row["id"] if row else None, username_key, "login_failed", "Credenciais inválidas ou conta inativa.")
            return None, "Usuário ou senha inválidos, ou conta desativada."
        db.execute("UPDATE users SET last_login_at=CURRENT_TIMESTAMP WHERE id=?", (row["id"],))
        _event(db, row["id"], username_key, "login_success")
        return {k: row[k] for k in ("id", "username", "display_name", "role", "must_change_password")}, None


def get_user(user_id):
    with transaction() as db:
        row = db.execute(
            "SELECT id,username,display_name,role,status,last_login_at,must_change_password FROM users WHERE id=?",
            (user_id,),
        ).fetchone()
        return dict(row) if row else None


def list_users():
    with transaction() as db:
        return db.execute(
            "SELECT id,username,display_name,role,status,created_at,last_login_at,must_change_password FROM users ORDER BY created_at,username"
        ).fetchall()


def list_auth_events(limit=100):
    if not isinstance(limit, int) or limit < 1 or limit > 500:
        raise ValueError("O limite deve estar entre 1 e 500 eventos.")
    with transaction() as db:
        return db.execute(
            """SELECT e.id,e.username_key,e.event_type,e.details,e.occurred_at,
                      u.display_name AS account_name
               FROM auth_events e LEFT JOIN users u ON u.id=e.user_id
               ORDER BY e.occurred_at DESC,e.id DESC LIMIT ?""",
            (limit,),
        ).fetchall()


def create_user(actor_user_id, username, display_name, password, role):
    username = _username(username)
    display_name = (display_name or "").strip()
    if not display_name or len(display_name) > 100:
        raise ValueError("Informe um nome de exibição válido.")
    if role not in ROLES or role == "administrator":
        raise ValueError("A criação de novas contas administradoras deve ser feita por procedimento de recuperação controlado.")
    _validate_password(password, username)
    password_hash = _hash_password(password)
    user_id = str(uuid4())
    with transaction() as db:
        actor = db.execute("SELECT role,status,username FROM users WHERE id=?", (actor_user_id,)).fetchone()
        if not actor or actor["status"] != "active" or actor["role"] != "administrator":
            raise PermissionError("Somente um administrador ativo pode criar contas.")
        db.execute(
            "INSERT INTO users(id,username,display_name,password_hash,role,must_change_password) VALUES(?,?,?,?,?,1)",
            (user_id, username, display_name, password_hash, role),
        )
        _event(db, actor_user_id, actor["username"], "user_created", f"Conta {username} criada com perfil {role}.")
    return user_id


def set_user_status(actor_user_id, target_user_id, enabled):
    if actor_user_id == target_user_id:
        raise ValueError("O administrador não pode desativar a própria conta.")
    with transaction() as db:
        actor = db.execute("SELECT role,status,username FROM users WHERE id=?", (actor_user_id,)).fetchone()
        target = db.execute("SELECT username,status FROM users WHERE id=?", (target_user_id,)).fetchone()
        if not actor or actor["status"] != "active" or actor["role"] != "administrator":
            raise PermissionError("Somente um administrador ativo pode alterar contas.")
        if not target:
            raise ValueError("Conta não encontrada.")
        status = "active" if enabled else "disabled"
        db.execute("UPDATE users SET status=?,updated_at=CURRENT_TIMESTAMP WHERE id=?", (status, target_user_id))
        _event(db, actor_user_id, actor["username"], "user_enabled" if enabled else "user_disabled", f"Conta {target['username']} alterada para {status}.")


def change_password(user_id, current_password, new_password, confirmation):
    if new_password != confirmation:
        raise ValueError("As novas senhas não coincidem.")
    if current_password == new_password:
        raise ValueError("A nova senha deve ser diferente da senha atual.")
    with transaction() as db:
        row = db.execute("SELECT username,password_hash,status FROM users WHERE id=?", (user_id,)).fetchone()
        if not row or row["status"] != "active" or not _verify_password(current_password or "", row["password_hash"]):
            raise ValueError("Senha atual incorreta ou conta inativa.")
        _validate_password(new_password, row["username"])
        new_hash = _hash_password(new_password)
        db.execute("UPDATE users SET password_hash=?,must_change_password=0,updated_at=CURRENT_TIMESTAMP WHERE id=?", (new_hash, user_id))
        _event(db, user_id, row["username"], "password_changed", "Senha alterada pelo próprio usuário.")


def record_logout(user_id):
    with transaction() as db:
        row = db.execute("SELECT username FROM users WHERE id=? AND status='active'", (user_id,)).fetchone()
        if row:
            _event(db, user_id, row["username"], "logout")
