"""Armazenamento privado e validado de documentos originais de laudos."""
import hashlib
import os
import re
import uuid
from pathlib import Path

from .database import transaction
from .services import new_id

MAX_DOCUMENT_BYTES = 20 * 1024 * 1024
ALLOWED_SIGNATURES = {
    "application/pdf": (b"%PDF-", ".pdf"),
    "image/png": (b"\\x89PNG\\r\\n\\x1a\\n", ".png"),
    "image/jpeg": (b"\\xff\\xd8\\xff", ".jpg"),
}


def document_root():
    raw = os.environ.get("AGROINTEL_DATA_DIR")
    base = Path(raw).expanduser().resolve() if raw else Path(__file__).resolve().parents[2] / "data"
    root = (base / "documents" / "reports").resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def _safe_original_name(filename):
    name = str(filename or "documento").replace("\\\\", "/").split("/")[-1]
    name = re.sub(r"[^A-Za-z0-9._-]", "_", name).strip("._")
    return (name[:120] or "documento")


def _detect_type(content):
    for mime, (signature, extension) in ALLOWED_SIGNATURES.items():
        if content.startswith(signature):
            return mime, extension
    raise ValueError("Formato não permitido ou assinatura do arquivo inválida. Envie PDF, PNG ou JPEG válido.")


def attach_report_document(org_id, report_id, filename, content):
    """Armazena bytes reais e vincula metadados; remove o arquivo se o DB falhar."""
    if not isinstance(content, (bytes, bytearray)) or not content:
        raise ValueError("O arquivo está vazio ou é inválido.")
    content = bytes(content)
    if len(content) > MAX_DOCUMENT_BYTES:
        raise ValueError("O arquivo excede o limite de 20 MB.")
    mime, extension = _detect_type(content)
    root = document_root()
    storage_key = f"{uuid.uuid4().hex}{extension}"
    destination = (root / storage_key).resolve()
    if destination.parent != root:
        raise ValueError("Destino de armazenamento inválido.")
    digest = hashlib.sha256(content).hexdigest()
    original_name = _safe_original_name(filename)
    temporary = root / f".{uuid.uuid4().hex}.tmp"
    try:
        with open(temporary, "xb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, destination)
        with transaction() as db:
            report = db.execute(
                "SELECT status,document_storage_key FROM reports WHERE id=? AND organization_id=?",
                (report_id, org_id),
            ).fetchone()
            if not report or report["status"] != "pending_review":
                raise ValueError("Laudo inexistente, de outra organização ou já encerrado.")
            if report["document_storage_key"]:
                raise ValueError("Este laudo já possui documento original. A substituição exige fluxo de retificação.")
            db.execute(
                """UPDATE reports SET document_filename=?,document_sha256=?,document_mime_type=?,
                   document_storage_key=?,document_size_bytes=? WHERE id=? AND organization_id=?""",
                (original_name, digest, mime, storage_key, len(content), report_id, org_id),
            )
            db.execute(
                "INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,reason) VALUES(?,?,?,?,?,?)",
                (new_id(), org_id, "report", report_id, "document_attached", f"sha256:{digest}"),
            )
        return {"filename": original_name, "sha256": digest, "mime_type": mime,
                "size_bytes": len(content), "storage_key": storage_key}
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    finally:
        temporary.unlink(missing_ok=True)


def read_report_document(org_id, report_id):
    """Lê o original por chave interna; nunca aceita caminho fornecido pelo usuário."""
    with transaction() as db:
        row = db.execute(
            "SELECT document_storage_key FROM reports WHERE id=? AND organization_id=?",
            (report_id, org_id),
        ).fetchone()
    if not row or not row["document_storage_key"]:
        raise FileNotFoundError("Documento original não encontrado.")
    key = row["document_storage_key"]
    if not re.fullmatch(r"[0-9a-f]{32}\\.(pdf|png|jpg)", key):
        raise ValueError("Chave de armazenamento inválida.")
    root = document_root()
    path = (root / key).resolve()
    if path.parent != root or not path.is_file():
        raise FileNotFoundError("Arquivo original ausente; restauração do backup necessária.")
    return path.read_bytes()
