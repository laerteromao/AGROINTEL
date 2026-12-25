"""Backup e restauração conjunta do SQLite e dos documentos originais."""
import hashlib
import json
import os
import re
import shutil
import sqlite3
import tempfile
import uuid
import zipfile
from pathlib import Path, PurePosixPath

from . import database
from .document_storage import document_root

FORMAT_VERSION = 1
MAX_BACKUP_BYTES = 2 * 1024 * 1024 * 1024

KNOWN_SYSTEM_FILES = {"thumbs.db", "desktop.ini", ".ds_store", "ehthumbs.db"}


def list_document_anomalies():
    """Lista arquivos não reconhecidos ou sem vínculo no banco, sem alterá-los."""
    root = document_root()
    with sqlite3.connect(database.database_path()) as db:
        expected = set(_document_records(db))
    anomalies = []
    for path in sorted(root.rglob("*")):
        if path.is_dir() and not path.is_symlink():
            continue
        relative = path.relative_to(root).as_posix()
        if path.name.lower() in KNOWN_SYSTEM_FILES:
            continue
        if path.is_symlink():
            anomalies.append({"name": relative, "reason": "link simbólico"})
        elif not re.fullmatch(r"[0-9a-f]{32}\\.(pdf|png|jpg)", relative):
            anomalies.append({"name": relative, "reason": "nome ou caminho não reconhecido"})
        elif relative not in expected:
            anomalies.append({"name": relative, "reason": "documento sem registro no banco"})
    return anomalies


def quarantine_document_anomalies(confirmed=False):
    """Move anomalias para quarentena somente após confirmação explícita."""
    if not confirmed:
        raise ValueError("Confirme explicitamente a movimentação para quarentena.")
    root = document_root()
    anomalies = list_document_anomalies()
    if not anomalies:
        return []
    quarantine_dir = root.parent / "quarantine" / uuid.uuid4().hex
    moved = []
    for item in anomalies:
        source = root / item["name"]
        destination = quarantine_dir / item["name"]
        destination.parent.mkdir(parents=True, exist_ok=True)
        os.replace(source, destination)
        moved.append({
            "name": item["name"],
            "reason": item["reason"],
            "quarantine_path": str(destination),
        })
    return moved


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _document_records(connection):
    """Retorna a relação autoritativa de documentos referenciados pelo banco."""
    rows = connection.execute(
        """SELECT document_storage_key,document_sha256,document_size_bytes
           FROM reports WHERE document_storage_key IS NOT NULL
           UNION ALL
           SELECT document_storage_key,document_sha256,document_size_bytes
           FROM report_revisions WHERE document_storage_key IS NOT NULL"""
    ).fetchall()
    records = {}
    for key, digest, size in rows:
        metadata = (digest, size)
        if key in records and records[key] != metadata:
            raise ValueError("Metadados divergentes para o mesmo documento no banco.")
        records[key] = metadata
    return records


def create_full_backup(destination):
    """Cria pacote ZIP consistente com DB SQLite e documentos, sem alterar origem."""
    target = Path(destination).expanduser().resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    db_source = database.database_path()
    if not db_source.is_file():
        raise FileNotFoundError("Banco de dados não encontrado.")
    with tempfile.TemporaryDirectory(prefix="agrointel-backup-") as tmp:
        tmpdir = Path(tmp)
        snapshot = tmpdir / "database.sqlite3"
        database.backup_database(snapshot)
        entries = {"database.sqlite3": {"sha256": _sha256(snapshot), "size": snapshot.stat().st_size}}
        files = [(snapshot, "database.sqlite3")]
        with sqlite3.connect(snapshot) as snapshot_db:
            expected_documents = _document_records(snapshot_db)
        root = document_root()
        disk_documents = {}
        for path in sorted(root.rglob("*")):
            if path.is_symlink():
                raise ValueError("Backup interrompido: link simbólico encontrado na pasta de documentos.")
            if path.is_file():
                if path.name.lower() in KNOWN_SYSTEM_FILES:
                    continue
                relative = path.relative_to(root).as_posix()
                if not re.fullmatch(r"[0-9a-f]{32}\.(pdf|png|jpg)", relative):
                    raise ValueError(
                        f"Arquivo inesperado na pasta de documentos: {relative}. "
                        "Revise a lista de anomalias e mova-o para quarentena com confirmação."
                    )
                disk_documents[relative] = path
        if set(disk_documents) != set(expected_documents):
            raise ValueError("Backup interrompido: arquivos no disco não correspondem aos documentos registrados no banco.")
        for relative, (expected_hash, expected_size) in sorted(expected_documents.items()):
            path = disk_documents[relative]
            if path.stat().st_size != expected_size or _sha256(path) != expected_hash:
                raise ValueError(f"Falha de integridade no documento original {relative}.")
            archive_name = f"documents/{relative}"
            entries[archive_name] = {"sha256": expected_hash, "size": expected_size}
            files.append((path, archive_name))
        manifest = {"format_version": FORMAT_VERSION, "schema_version": database.SCHEMA_VERSION, "files": entries}
        temporary = target.with_name(target.name + ".tmp")
        try:
            with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, sort_keys=True))
                for source, name in files:
                    archive.write(source, name)
            os.replace(temporary, target)
        finally:
            temporary.unlink(missing_ok=True)
    return {"path": str(target), "files": len(entries), "size_bytes": target.stat().st_size}


def _validate_archive(archive):
    """Valida nomes canônicos, estrutura e metadados antes de extrair qualquer byte."""
    names = archive.namelist()
    if len(names) != len(set(names)) or "manifest.json" not in names:
        raise ValueError("Pacote de backup inválido: nomes duplicados ou manifesto ausente.")

    for name in names:
        if name in {"manifest.json", "database.sqlite3"}:
            continue
        if not re.fullmatch(r"documents/[0-9a-f]{32}\.(pdf|png|jpg)", name):
            raise ValueError("Pacote de backup contém nome de arquivo não permitido.")

    try:
        manifest = json.loads(archive.read("manifest.json"))
    except (json.JSONDecodeError, UnicodeDecodeError, KeyError) as exc:
        raise ValueError("Manifesto do backup inválido.") from exc
    if not isinstance(manifest, dict) or manifest.get("format_version") != FORMAT_VERSION:
        raise ValueError("Versão do pacote de backup não suportada.")
    files = manifest.get("files")
    if not isinstance(files, dict):
        raise ValueError("Manifesto do backup inválido.")
    expected = set(files)
    if expected != set(names) - {"manifest.json"} or "database.sqlite3" not in expected:
        raise ValueError("Conteúdo do pacote não corresponde ao manifesto.")

    total = 0
    for name, metadata in files.items():
        if name != "database.sqlite3" and not re.fullmatch(r"documents/[0-9a-f]{32}\.(pdf|png|jpg)", name):
            raise ValueError("Manifesto contém nome de arquivo não permitido.")
        if not isinstance(metadata, dict):
            raise ValueError("Metadados de arquivo inválidos.")
        digest = metadata.get("sha256")
        size = metadata.get("size")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("Hash de arquivo inválido no manifesto.")
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            raise ValueError("Tamanho de arquivo inválido no manifesto.")
        info = archive.getinfo(name)
        total += info.file_size
        if info.file_size != size or info.file_size > MAX_BACKUP_BYTES:
            raise ValueError("Tamanho de arquivo inconsistente no backup.")
    if total > MAX_BACKUP_BYTES:
        raise ValueError("Backup excede o limite de restauração de 2 GiB.")
    return manifest


def restore_full_backup(source):
    """Valida integralmente antes de trocar DB e documentos; restaura rollback em falha."""
    backup = Path(source).expanduser().resolve()
    if not backup.is_file():
        raise FileNotFoundError("Arquivo de backup não encontrado.")
    base = database.database_path().parent
    docs_parent = base / "documents"
    docs_target = document_root()
    with tempfile.TemporaryDirectory(prefix="agrointel-restore-", dir=base) as tmp:
        stage = Path(tmp)
        with zipfile.ZipFile(backup, "r") as archive:
            manifest = _validate_archive(archive)
            for name, metadata in manifest["files"].items():
                if name.startswith("documents/"):
                    relative = name[len("documents/"):]
                    destination = stage / "documents" / "reports" / relative
                else:
                    destination = stage / name
                resolved_destination = destination.resolve()
                allowed_root = (stage / "documents" / "reports").resolve() if name.startswith("documents/") else stage.resolve()
                if resolved_destination.parent != allowed_root:
                    raise ValueError("Destino de restauração inválido.")
                destination.parent.mkdir(parents=True, exist_ok=True)
                digest = hashlib.sha256()
                size = 0
                with archive.open(name, "r") as source_stream, open(destination, "xb") as output:
                    while True:
                        chunk = source_stream.read(1024 * 1024)
                        if not chunk:
                            break
                        digest.update(chunk)
                        size += len(chunk)
                        output.write(chunk)
                if size != metadata["size"] or digest.hexdigest() != metadata["sha256"]:
                    raise ValueError(f"Falha de integridade no arquivo {name}.")
        staged_db = stage / "database.sqlite3"
        with sqlite3.connect(staged_db) as check:
            if check.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("Banco do backup não passou no integrity_check.")
            if check.execute("PRAGMA foreign_key_check").fetchall():
                raise ValueError("Banco do backup contém violações de chaves estrangeiras.")
            version = check.execute("PRAGMA user_version").fetchone()[0]
            if version != manifest.get("schema_version") or version > database.SCHEMA_VERSION:
                raise ValueError("Versão do banco incompatível com o aplicativo.")
            expected_documents = _document_records(check)
            archived_documents = {
                name[len("documents/"):]: (metadata["sha256"], metadata["size"])
                for name, metadata in manifest["files"].items() if name.startswith("documents/")
            }
            if archived_documents != expected_documents:
                raise ValueError("Os documentos do backup não correspondem aos registros e hashes do banco.")
        staged_docs = stage / "documents" / "reports"
        staged_docs.mkdir(parents=True, exist_ok=True)
        live_db = database.database_path()
        backup_db = stage / "previous.sqlite3"
        live_docs = docs_parent / "reports"
        old_docs = stage / "previous-reports"
        had_db, had_docs = live_db.exists(), live_docs.exists()
        try:
            for suffix in ("-wal", "-shm"):
                Path(str(live_db) + suffix).unlink(missing_ok=True)
            if had_db:
                os.replace(live_db, backup_db)
            if had_docs:
                os.replace(live_docs, old_docs)
            os.replace(staged_db, live_db)
            os.replace(staged_docs, live_docs)
        except Exception:
            if live_db.exists():
                live_db.unlink()
            if live_docs.exists():
                shutil.rmtree(live_docs)
            if had_db and backup_db.exists():
                os.replace(backup_db, live_db)
            if had_docs and old_docs.exists():
                os.replace(old_docs, live_docs)
            raise
    return {"database": str(database.database_path()), "schema_version": version,
            "documents_restored": len([n for n in manifest["files"] if n.startswith("documents/")])}
