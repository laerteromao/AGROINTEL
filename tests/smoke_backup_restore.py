"""Ensaio ponta a ponta de backup/restauração em diretório temporário isolado."""
import os
import tempfile
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from agrointel import database
from agrointel.backup_service import create_full_backup, restore_full_backup
from agrointel.document_storage import attach_report_document, read_report_document
from agrointel.services import create_report, ensure_default_organization


def main():
    with tempfile.TemporaryDirectory(prefix="agrointel-backup-smoke-") as data_dir:
        os.environ["AGROINTEL_DATA_DIR"] = data_dir
        database.initialize_database()
        organization_id = ensure_default_organization()
        report_id = create_report(organization_id, "SMOKE-BACKUP-001")
        original_document = b"%PDF-1.7\\nAGROINTEL BACKUP SMOKE TEST\\n"
        attach_report_document(organization_id, report_id, "smoke.pdf", original_document)

        backup_path = Path(data_dir) / "exports" / "smoke-backup.zip"
        result = create_full_backup(backup_path)
        if result.get("files") != 2 or not backup_path.is_file():
            raise RuntimeError("O pacote de backup não contém banco e documento.")

        with database.transaction() as db:
            db.execute("UPDATE reports SET status='rejected' WHERE id=?", (report_id,))
        document_files = list((Path(data_dir) / "documents" / "reports").glob("*.pdf"))
        if len(document_files) != 1:
            raise RuntimeError("Não foi possível localizar o documento de teste.")
        document_files[0].unlink()

        restored = restore_full_backup(backup_path)
        if restored.get("schema_version") != 15:
            raise RuntimeError(f"Schema restaurado inesperado: {restored.get('schema_version')}")
        if restored.get("documents_restored") != 1:
            raise RuntimeError("O documento original não foi restaurado.")
        if read_report_document(organization_id, report_id) != original_document:
            raise RuntimeError("O conteúdo documental restaurado diverge do original.")
        with database.transaction() as db:
            status = db.execute("SELECT status FROM reports WHERE id=?", (report_id,)).fetchone()[0]
        integrity = database.integrity_report()
        if status != "pending_review" or integrity["integrity"] != "ok" or integrity["foreign_key_violations"]:
            raise RuntimeError("A restauração não preservou o estado/integridade do banco.")
        print("BACKUP SMOKE OK: banco, documento, schema v15 e integridade restaurados.")


if __name__ == "__main__":
    main()
