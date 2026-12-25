"""Armazenamento privado e validado de documentos originais de laudos."""
import hashlib
import json
import os
import re
import uuid
from pathlib import Path

from .database import transaction
from .services import new_id

MAX_DOCUMENT_BYTES = 20 * 1024 * 1024
ALLOWED_SIGNATURES = {
    "application/pdf": (b"%PDF-", ".pdf"),
    "image/png": (b"\x89PNG\r\n\x1a\n", ".png"),
    "image/jpeg": (b"\xff\xd8\xff", ".jpg"),
}


def document_root():
    raw = os.environ.get("AGROINTEL_DATA_DIR")
    base = Path(raw).expanduser().resolve() if raw else Path(__file__).resolve().parents[2] / "data"
    root = (base / "documents" / "reports").resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def _safe_original_name(filename):
    name = str(filename or "documento").replace("\\", "/").split("/")[-1]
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
                """UPDATE report_revisions SET document_filename=?,document_sha256=?,document_mime_type=?,
                   document_storage_key=?,document_size_bytes=?
                   WHERE report_id=? AND version_number=1 AND revision_kind='original' AND document_storage_key IS NULL""",
                (original_name,digest,mime,storage_key,len(content),report_id),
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
            """SELECT document_storage_key,document_sha256,document_size_bytes
               FROM reports WHERE id=? AND organization_id=?""",
            (report_id, org_id),
        ).fetchone()
    if not row or not row["document_storage_key"]:
        raise FileNotFoundError("Documento original não encontrado.")
    key = row["document_storage_key"]
    if not re.fullmatch(r"[0-9a-f]{32}\.(pdf|png|jpg)", key):
        raise ValueError("Chave de armazenamento inválida.")
    root = document_root()
    path = (root / key).resolve()
    if path.parent != root or not path.is_file():
        raise FileNotFoundError("Arquivo original ausente; restauração do backup necessária.")
    content = path.read_bytes()
    if len(content) != row["document_size_bytes"] or hashlib.sha256(content).hexdigest() != row["document_sha256"]:
        raise ValueError("Falha de integridade: o documento original foi alterado ou está incompleto.")
    return content


def attach_report_revision(org_id, report_id, filename, content, revision_kind, reason, author_label=None):
    """Registra nova versão documental sem sobrescrever arquivos ou versões anteriores."""
    if revision_kind not in {"official_correction", "administrative_correction"}:
        raise ValueError("Tipo de revisão inválido.")
    reason = (reason or "").strip()
    author_label = (author_label or "").strip()
    if not reason:
        raise ValueError("Informe obrigatoriamente o motivo da revisão.")
    if revision_kind == "official_correction" and not author_label:
        raise ValueError("Informe o nome do responsável pela retificação oficial.")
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
                "SELECT id,status FROM reports WHERE id=? AND organization_id=?",
                (report_id, org_id),
            ).fetchone()
            if not report:
                raise ValueError("Laudo inexistente ou de outra organização.")
            current_revision = db.execute(
                "SELECT id FROM report_revisions WHERE report_id=? AND is_current=1",
                (report_id,),
            ).fetchone()
            if not current_revision:
                raise ValueError("A versão vigente do laudo não foi encontrada.")
            current = db.execute(
                "SELECT COALESCE(MAX(version_number),0) AS version FROM report_revisions WHERE report_id=?",
                (report_id,),
            ).fetchone()["version"]
            if revision_kind == "official_correction":
                db.execute(
                    """INSERT INTO report_sample_link_history(
                       id,report_id,sample_id,report_revision_id,laboratory_sample_label,link_status)
                       SELECT lower(hex(randomblob(16))),report_id,sample_id,report_revision_id,
                              laboratory_sample_label,link_status
                       FROM report_samples WHERE report_id=?""",
                    (report_id,),
                )
                db.execute(
                    """UPDATE lab_result_normalizations SET status='superseded'
                       WHERE lab_result_id IN (SELECT id FROM lab_results WHERE report_id=?)
                       AND status IN ('pending_review','approved','rejected')""",
                    (report_id,),
                )
                db.execute(
                    """UPDATE lab_result_catalog_links SET status='superseded'
                       WHERE lab_result_id IN (SELECT id FROM lab_results WHERE report_id=?)
                       AND status IN ('pending_review','approved','rejected')""",
                    (report_id,),
                )
                db.execute(
                    "UPDATE lab_results SET record_status='superseded' WHERE report_id=? AND record_status='active'",
                    (report_id,),
                )
                db.execute("DELETE FROM report_samples WHERE report_id=?", (report_id,))
                db.execute(
                    """UPDATE reports SET status='pending_review',reviewed_at=NULL,review_notes=NULL
                       WHERE id=? AND organization_id=?""",
                    (report_id,org_id),
                )
            db.execute(
                "UPDATE report_revisions SET is_current=0 WHERE report_id=? AND is_current=1",
                (report_id,),
            )
            revision_id = new_id()
            db.execute(
                """INSERT INTO report_revisions(
                   id,report_id,organization_id,version_number,revision_kind,reason,
                   document_filename,document_sha256,document_mime_type,document_storage_key,
                   document_size_bytes,author_label,is_current)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?,1)""",
                (revision_id,report_id,org_id,current+1,revision_kind,reason,
                 original_name,digest,mime,storage_key,len(content),
                 author_label or None),
            )
            if revision_kind == "administrative_correction":
                # A correção administrativa troca somente o documento. Os vínculos
                # confirmados/rejeitados/pedentes continuam válidos e passam a
                # apontar para a revisão documental vigente.
                links = db.execute(
                    """SELECT sample_id,report_revision_id,link_status,laboratory_sample_label
                       FROM report_samples WHERE report_id=?""",
                    (report_id,),
                ).fetchall()
                for link in links:
                    before = {
                        "report_revision_id": link["report_revision_id"],
                        "link_status": link["link_status"],
                        "laboratory_sample_label": link["laboratory_sample_label"],
                    }
                    after = {
                        "report_revision_id": revision_id,
                        "link_status": link["link_status"],
                        "laboratory_sample_label": link["laboratory_sample_label"],
                    }
                    db.execute(
                        """UPDATE report_samples SET report_revision_id=?
                           WHERE report_id=? AND sample_id=?""",
                        (revision_id,report_id,link["sample_id"]),
                    )
                    db.execute(
                        """INSERT INTO audit_events(
                           id,organization_id,entity_type,entity_id,action,reason,
                           actor_label,before_json,after_json)
                           VALUES(?,?,?,?,?,?,?,?,?)""",
                        (new_id(),org_id,"report_sample",report_id,
                         "administrative_revision_carried_forward",reason,
                         author_label or None,
                         json.dumps(before,ensure_ascii=False,sort_keys=True),
                         json.dumps(after,ensure_ascii=False,sort_keys=True)),
                    )
            db.execute(
                """UPDATE reports SET document_filename=?,document_sha256=?,document_mime_type=?,
                   document_storage_key=?,document_size_bytes=? WHERE id=? AND organization_id=?""",
                (original_name,digest,mime,storage_key,len(content),report_id,org_id),
            )
            db.execute(
                """INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,reason)
                   VALUES(?,?,?,?,?,?)""",
                (new_id(),org_id,"report",report_id,"revision_"+revision_kind,
                 f"Responsável: {author_label or 'não informado'}. Motivo: {reason}"),
            )
        return {"revision_id":revision_id,"version_number":current+1,"filename":original_name,
                "sha256":digest,"mime_type":mime,"size_bytes":len(content),"storage_key":storage_key}
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    finally:
        temporary.unlink(missing_ok=True)


def read_report_revision_document(org_id, revision_id):
    """Lê o documento de uma versão específica dentro da organização."""
    with transaction() as db:
        row = db.execute(
            """SELECT document_storage_key,document_sha256,document_size_bytes
               FROM report_revisions WHERE id=? AND organization_id=?""",
            (revision_id,org_id),
        ).fetchone()
    if not row or not row["document_storage_key"]:
        raise FileNotFoundError("Documento desta versão não encontrado.")
    key=row["document_storage_key"]
    if not re.fullmatch(r"[0-9a-f]{32}\.(pdf|png|jpg)",key):
        raise ValueError("Chave de armazenamento inválida.")
    root=document_root()
    path=(root/key).resolve()
    if path.parent!=root or not path.is_file():
        raise FileNotFoundError("Arquivo da versão ausente; restauração do backup necessária.")
    content=path.read_bytes()
    if len(content)!=row["document_size_bytes"] or hashlib.sha256(content).hexdigest()!=row["document_sha256"]:
        raise ValueError("Falha de integridade: o documento desta versão foi alterado ou está incompleto.")
    return content
