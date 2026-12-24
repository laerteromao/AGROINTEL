"""Backup e restauração conjunta do SQLite e dos documentos originais."""
import hashlib
import json
import os
import shutil
import sqlite3
import tempfile
import zipfile
import re
from pathlib import Path, PurePosixPath

from . import database
from .document_storage import document_root

FORMAT_VERSION = 1
MAX_BACKUP_BYTES = 2 * 1024 * 1024 * 1024
MAX_BACKUP_FILES = 100_000
MAX_MANIFEST_BYTES = 1_000_000


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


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
        root = document_root()
        for path in sorted(root.rglob("*")):
            if path.is_symlink():
                raise ValueError("Backup interrompido: link simbólico encontrado na pasta de documentos.")
            if path.is_file():
                relative = path.relative_to(root).as_posix()
                if Path(relative).name.startswith(".") or "/" in relative or "\\" in relative:
                    raise ValueError("Estrutura inesperada na pasta de documentos.")
                archive_name = f"documents/{relative}"
                entries[archive_name] = {"sha256": _sha256(path), "size": path.stat().st_size}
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
    names = archive.namelist()
    if len(names) > MAX_BACKUP_FILES:
        raise ValueError("Backup contém quantidade excessiva de arquivos.")
    if len(names) != len(set(names)) or "manifest.json" not in names:
        raise ValueError("Pacote de backup inválido: nomes duplicados ou manifesto ausente.")
    for name in names:
        p = PurePosixPath(name)
        if p.is_absolute() or ".." in p.parts or "\\" in name or ":" in name or name.endswith("/"):
            raise ValueError("Pacote de backup contém caminho inseguro.")
        if name != "manifest.json" and name != "database.sqlite3":
            if not name.startswith("documents/") or len(p.parts) != 2:
                raise ValueError("Pacote contém caminho de documento fora da estrutura permitida.")
            if not re.fullmatch(r"documents/[0-9a-f]{32}\\.(pdf|png|jpg)", name):
                raise ValueError("Nome de documento inválido no pacote de backup.")
    manifest_info = archive.getinfo("manifest.json")
    if manifest_info.file_size > MAX_MANIFEST_BYTES:
        raise ValueError("Manifesto do backup excede o limite permitido.")
    manifest = json.loads(archive.read("manifest.json"))
    if not isinstance(manifest, dict) or manifest.get("format_version") != FORMAT_VERSION:
        raise ValueError("Versão ou estrutura do pacote de backup não suportada.")
    files = manifest.get("files")
    if not isinstance(files, dict):
        raise ValueError("Manifesto do backup não contém uma lista de arquivos válida.")
    expected = set(files)
    if expected != set(names) - {"manifest.json"} or "database.sqlite3" not in expected:
        raise ValueError("Conteúdo do pacote não corresponde ao manifesto.")
    total = 0
    for name, metadata in files.items():
        if not isinstance(metadata, dict):
            raise ValueError("Metadados de arquivo inválidos no manifesto.")
        size = metadata.get("size")
        digest = metadata.get("sha256")
        if not isinstance(size, int) or size < 0 or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("Tamanho ou hash inválido no manifesto.")
        info = archive.getinfo(name)
        if info.compress_type not in {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED}:
            raise ValueError("Método de compressão não suportado no backup.")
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
                destination.parent.mkdir(parents=True, exist_ok=True)
                digest = hashlib.sha256()
                copied = 0
                with archive.open(name, "r") as source_stream, open(destination, "xb") as target_stream:
                    while True:
                        chunk = source_stream.read(1024 * 1024)
                        if not chunk:
                            break
                        copied += len(chunk)
                        if copied > metadata["size"] or copied > MAX_BACKUP_BYTES:
                            raise ValueError(f"Arquivo {name} excedeu o tamanho declarado.")
                        digest.update(chunk)
                        target_stream.write(chunk)
                if copied != metadata["size"] or digest.hexdigest() != metadata["sha256"]:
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
