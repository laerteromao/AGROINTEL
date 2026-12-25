"""SQLite local com caminho estável, chaves estrangeiras e migrações."""
import os
import sqlite3
from pathlib import Path
from contextlib import contextmanager

ROOT = Path(__file__).resolve().parents[2]
DB_NAME = "agrointel_mvp.db"
SCHEMA_VERSION = 18

def database_path():
    raw = os.environ.get("AGROINTEL_DATA_DIR")
    folder = Path(raw).expanduser().resolve() if raw else ROOT / "data"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / DB_NAME

def connect():
    db = sqlite3.connect(database_path(), timeout=15)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA recursive_triggers=ON")
    db.execute("PRAGMA busy_timeout=15000")
    db.execute("PRAGMA journal_mode=WAL")
    return db

@contextmanager
def transaction():
    db = connect()
    try:
        with db:
            yield db
    finally:
        db.close()

def initialize_database():
    path = database_path()
    with transaction() as db:
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version > SCHEMA_VERSION:
            raise RuntimeError("A versão do banco é superior à suportada pelo aplicativo.")
        if version < 1:
            _run_migration(db, SCHEMA_V1, 1)
            version = 1
        if version < 2:
            _run_migration(db, SCHEMA_V2, 2)
            version = 2
        if version < 3:
            _run_migration(db, SCHEMA_V3, 3)
            version = 3
        if version < 4:
            _run_migration(db, SCHEMA_V4, 4)
            version = 4
        if version < 5:
            _run_migration(db, SCHEMA_V5, 5)
            version = 5
        if version < 6:
            _run_migration(db, SCHEMA_V6, 6)
            version = 6
        if version < 7:
            _run_migration(db, SCHEMA_V7, 7)
            version = 7
        if version < 8:
            _run_migration(db, SCHEMA_V8, 8)
            version = 8
        if version < 9:
            _run_migration(db, SCHEMA_V9, 9)
            version = 9
        if version < 10:
            _run_migration(db, SCHEMA_V10, 10)
            version = 10
        if version < 11:
            _run_migration(db, SCHEMA_V11, 11)
            version = 11
        if version < 12:
            _run_migration(db, SCHEMA_V12, 12)
            version = 12
        if version < 13:
            _run_migration(db, SCHEMA_V13, 13)
            version = 13
        if version < 14:
            _run_migration(db, SCHEMA_V14, 14)
            version = 14
        if version < 15:
            _run_migration(db, SCHEMA_V15, 15)
            version = 15
        if version < 16:
            _run_migration(db, SCHEMA_V16, 16)
            version = 16
        if version < 17:
            _run_migration(db, SCHEMA_V17, 17)
            version = 17
        if version < 18:
            _run_migration(db, SCHEMA_V18, 18)
    return path

SCHEMA_V1 = """
CREATE TABLE organizations(id TEXT PRIMARY KEY, name TEXT NOT NULL CHECK(length(trim(name))>0), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE clients(id TEXT PRIMARY KEY, organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE RESTRICT, name TEXT NOT NULL CHECK(length(trim(name))>0), phone TEXT, email TEXT, status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','inactive','archived')), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE properties(id TEXT PRIMARY KEY, organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE RESTRICT, client_id TEXT REFERENCES clients(id) ON DELETE RESTRICT, name TEXT NOT NULL CHECK(length(trim(name))>0), municipality TEXT, state TEXT, total_area_ha REAL CHECK(total_area_ha IS NULL OR total_area_ha>0), status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','inactive','archived')), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE fields(id TEXT PRIMARY KEY, organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE RESTRICT, property_id TEXT NOT NULL REFERENCES properties(id) ON DELETE RESTRICT, code TEXT NOT NULL CHECK(length(trim(code))>0), name TEXT, area_ha REAL CHECK(area_ha IS NULL OR area_ha>0), previous_crop TEXT, cultivation_system TEXT, status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','inactive','archived')), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(property_id,code));
CREATE TABLE seasons(id TEXT PRIMARY KEY, organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE RESTRICT, name TEXT NOT NULL CHECK(length(trim(name))>0), start_date TEXT, end_date TEXT, CHECK(start_date IS NULL OR end_date IS NULL OR end_date>=start_date));
CREATE TABLE samples(id TEXT PRIMARY KEY, organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE RESTRICT, sample_code TEXT NOT NULL CHECK(length(trim(sample_code))>0), collected_at TEXT, depth_top_cm REAL, depth_bottom_cm REAL, purpose TEXT, sampling_strategy TEXT, subsample_count INTEGER CHECK(subsample_count IS NULL OR subsample_count>0), location_status TEXT NOT NULL DEFAULT 'unknown' CHECK(location_status IN ('known','partial','unknown')), representativeness_status TEXT NOT NULL DEFAULT 'not_assessed' CHECK(representativeness_status IN ('not_assessed','under_review','accepted_with_notes','rejected_for_use')), notes TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, CHECK(depth_top_cm IS NULL OR depth_bottom_cm IS NULL OR depth_bottom_cm>depth_top_cm), UNIQUE(organization_id,sample_code));
CREATE TABLE sample_territory_links(id TEXT PRIMARY KEY, sample_id TEXT NOT NULL REFERENCES samples(id) ON DELETE RESTRICT, field_id TEXT REFERENCES fields(id) ON DELETE RESTRICT, independent_area_name TEXT, coverage_description TEXT, CHECK((field_id IS NOT NULL AND independent_area_name IS NULL) OR (field_id IS NULL AND independent_area_name IS NOT NULL)));
CREATE TABLE laboratories(id TEXT PRIMARY KEY, organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE RESTRICT, name TEXT NOT NULL CHECK(length(trim(name))>0), status TEXT NOT NULL DEFAULT 'active');
CREATE TABLE reports(id TEXT PRIMARY KEY, organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE RESTRICT, laboratory_id TEXT REFERENCES laboratories(id) ON DELETE RESTRICT, report_code TEXT NOT NULL CHECK(length(trim(report_code))>0), issued_at TEXT, received_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, status TEXT NOT NULL DEFAULT 'pending_review' CHECK(status IN ('pending_review','accepted','rejected','superseded')), notes TEXT, UNIQUE(organization_id,report_code));
CREATE TABLE report_samples(report_id TEXT NOT NULL REFERENCES reports(id) ON DELETE RESTRICT, sample_id TEXT NOT NULL REFERENCES samples(id) ON DELETE RESTRICT, laboratory_sample_label TEXT, link_status TEXT NOT NULL DEFAULT 'pending' CHECK(link_status IN ('pending','confirmed','rejected')), PRIMARY KEY(report_id,sample_id));
CREATE TABLE lab_results(id TEXT PRIMARY KEY, report_id TEXT NOT NULL REFERENCES reports(id) ON DELETE RESTRICT, sample_id TEXT REFERENCES samples(id) ON DELETE RESTRICT, original_parameter_label TEXT NOT NULL, original_value_text TEXT NOT NULL, original_unit_text TEXT, parameter_code TEXT, method_code TEXT, normalized_value REAL, normalized_unit TEXT, quality_status TEXT NOT NULL DEFAULT 'unreviewed' CHECK(quality_status IN ('unreviewed','accepted','accepted_with_warning','restricted','rejected_for_use')), notes TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE audit_events(id TEXT PRIMARY KEY, organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE RESTRICT, entity_type TEXT NOT NULL, entity_id TEXT NOT NULL, action TEXT NOT NULL, reason TEXT, occurred_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE INDEX idx_properties_org ON properties(organization_id);
CREATE INDEX idx_fields_property ON fields(property_id);
CREATE INDEX idx_samples_org ON samples(organization_id);
CREATE INDEX idx_reports_org ON reports(organization_id);
CREATE INDEX idx_results_report ON lab_results(report_id);
CREATE INDEX idx_results_sample ON lab_results(sample_id);
"""

def _run_migration(db, script, target_version):
    try:
        db.executescript("BEGIN IMMEDIATE;\n" + script + f"\nPRAGMA user_version={int(target_version)};\nCOMMIT;")
    except Exception:
        if db.in_transaction: db.rollback()
        raise

SCHEMA_V2 = """
ALTER TABLE reports ADD COLUMN document_filename TEXT;
ALTER TABLE reports ADD COLUMN document_sha256 TEXT;
ALTER TABLE reports ADD COLUMN document_mime_type TEXT;
ALTER TABLE reports ADD COLUMN reviewed_at TEXT;
ALTER TABLE reports ADD COLUMN review_notes TEXT;
CREATE INDEX idx_reports_status ON reports(status);
CREATE INDEX idx_report_samples_status ON report_samples(link_status);
CREATE INDEX idx_results_quality ON lab_results(quality_status);
"""

def integrity_report():
    with transaction() as db:
        return {"integrity": db.execute("PRAGMA integrity_check").fetchone()[0], "foreign_key_violations": [tuple(x) for x in db.execute("PRAGMA foreign_key_check")], "schema_version": db.execute("PRAGMA user_version").fetchone()[0], "database": str(database_path())}

def backup_database(destination):
    target = Path(destination).expanduser().resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    source = connect()
    try:
        with sqlite3.connect(target) as dest:
            source.backup(dest)
    finally:
        source.close()
    return target


SCHEMA_V3 = """
-- Impede relações cruzadas entre organizações, mesmo se um serviço cometer erro.
CREATE TRIGGER trg_fields_org_insert BEFORE INSERT ON fields
WHEN NOT EXISTS (SELECT 1 FROM properties p WHERE p.id=NEW.property_id AND p.organization_id=NEW.organization_id)
BEGIN SELECT RAISE(ABORT, 'field/property organization mismatch'); END;
CREATE TRIGGER trg_fields_org_update BEFORE UPDATE OF organization_id,property_id ON fields
WHEN NOT EXISTS (SELECT 1 FROM properties p WHERE p.id=NEW.property_id AND p.organization_id=NEW.organization_id)
BEGIN SELECT RAISE(ABORT, 'field/property organization mismatch'); END;
CREATE TRIGGER trg_sample_field_org_insert BEFORE INSERT ON sample_territory_links
WHEN NEW.field_id IS NOT NULL AND NOT EXISTS (
 SELECT 1 FROM samples s JOIN fields f ON f.id=NEW.field_id
 WHERE s.id=NEW.sample_id AND s.organization_id=f.organization_id)
BEGIN SELECT RAISE(ABORT, 'sample/field organization mismatch'); END;
CREATE TRIGGER trg_report_lab_org_insert BEFORE INSERT ON reports
WHEN NEW.laboratory_id IS NOT NULL AND NOT EXISTS (
 SELECT 1 FROM laboratories l WHERE l.id=NEW.laboratory_id AND l.organization_id=NEW.organization_id)
BEGIN SELECT RAISE(ABORT, 'report/laboratory organization mismatch'); END;
CREATE TRIGGER trg_report_lab_org_update BEFORE UPDATE OF organization_id,laboratory_id ON reports
WHEN NEW.laboratory_id IS NOT NULL AND NOT EXISTS (
 SELECT 1 FROM laboratories l WHERE l.id=NEW.laboratory_id AND l.organization_id=NEW.organization_id)
BEGIN SELECT RAISE(ABORT, 'report/laboratory organization mismatch'); END;
CREATE TRIGGER trg_report_sample_org_insert BEFORE INSERT ON report_samples
WHEN NOT EXISTS (
 SELECT 1 FROM reports r JOIN samples s ON s.id=NEW.sample_id
 WHERE r.id=NEW.report_id AND r.organization_id=s.organization_id)
BEGIN SELECT RAISE(ABORT, 'report/sample organization mismatch'); END;
CREATE TRIGGER trg_lab_result_link_insert BEFORE INSERT ON lab_results
WHEN NEW.sample_id IS NOT NULL AND NOT EXISTS (
 SELECT 1 FROM report_samples rs WHERE rs.report_id=NEW.report_id
 AND rs.sample_id=NEW.sample_id AND rs.link_status='confirmed')
BEGIN SELECT RAISE(ABORT, 'lab result requires confirmed report/sample link'); END;
CREATE TRIGGER trg_lab_result_link_update BEFORE UPDATE OF report_id,sample_id ON lab_results
WHEN NEW.sample_id IS NOT NULL AND NOT EXISTS (
 SELECT 1 FROM report_samples rs WHERE rs.report_id=NEW.report_id
 AND rs.sample_id=NEW.sample_id AND rs.link_status='confirmed')
BEGIN SELECT RAISE(ABORT, 'lab result requires confirmed report/sample link'); END;
"""


SCHEMA_V4 = """
-- Completa as verificações de organização em operações de atualização.
CREATE TRIGGER trg_sample_field_org_update BEFORE UPDATE OF sample_id,field_id ON sample_territory_links
WHEN NEW.field_id IS NOT NULL AND NOT EXISTS (
 SELECT 1 FROM samples s JOIN fields f ON f.id=NEW.field_id
 WHERE s.id=NEW.sample_id AND s.organization_id=f.organization_id)
BEGIN SELECT RAISE(ABORT, 'sample/field organization mismatch'); END;

CREATE TRIGGER trg_report_sample_org_update BEFORE UPDATE OF report_id,sample_id ON report_samples
WHEN NOT EXISTS (
 SELECT 1 FROM reports r JOIN samples s ON s.id=NEW.sample_id
 WHERE r.id=NEW.report_id AND r.organization_id=s.organization_id)
BEGIN SELECT RAISE(ABORT, 'report/sample organization mismatch'); END;

-- Resultados laboratoriais precisam sempre de uma amostra e vínculo confirmado.
CREATE TRIGGER trg_lab_result_sample_required_insert BEFORE INSERT ON lab_results
WHEN NEW.sample_id IS NULL
BEGIN SELECT RAISE(ABORT, 'lab result requires a sample'); END;
CREATE TRIGGER trg_lab_result_sample_required_update BEFORE UPDATE OF sample_id ON lab_results
WHEN NEW.sample_id IS NULL
BEGIN SELECT RAISE(ABORT, 'lab result requires a sample'); END;

-- Um vínculo utilizado por resultados não pode ser rejeitado, removido ou redirecionado
-- silenciosamente. Uma futura rotina explícita de retificação deverá tratar isso.
CREATE TRIGGER trg_report_sample_protect_results_update BEFORE UPDATE OF report_id,sample_id,link_status ON report_samples
WHEN EXISTS (SELECT 1 FROM lab_results lr
             WHERE lr.report_id=OLD.report_id AND lr.sample_id=OLD.sample_id)
 AND (NEW.report_id<>OLD.report_id OR NEW.sample_id<>OLD.sample_id OR NEW.link_status<>'confirmed')
BEGIN SELECT RAISE(ABORT, 'report/sample link has results and cannot be changed'); END;

CREATE TRIGGER trg_report_sample_protect_results_delete BEFORE DELETE ON report_samples
WHEN EXISTS (SELECT 1 FROM lab_results lr
             WHERE lr.report_id=OLD.report_id AND lr.sample_id=OLD.sample_id)
BEGIN SELECT RAISE(ABORT, 'report/sample link has results and cannot be deleted'); END;
"""


SCHEMA_V5 = """
-- Metadados do arquivo original armazenado fora do banco e do repositório.
ALTER TABLE reports ADD COLUMN document_storage_key TEXT;
ALTER TABLE reports ADD COLUMN document_size_bytes INTEGER
    CHECK(document_size_bytes IS NULL OR document_size_bytes > 0);
CREATE UNIQUE INDEX idx_reports_document_storage_key
    ON reports(document_storage_key) WHERE document_storage_key IS NOT NULL;
"""


SCHEMA_V6 = """
-- Histórico imutável de versões documentais do laudo.
CREATE TABLE report_revisions(
 id TEXT PRIMARY KEY,
 report_id TEXT NOT NULL REFERENCES reports(id) ON DELETE RESTRICT,
 organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE RESTRICT,
 version_number INTEGER NOT NULL CHECK(version_number > 0),
 revision_kind TEXT NOT NULL CHECK(revision_kind IN ('original','official_correction','administrative_correction')),
 reason TEXT NOT NULL CHECK(length(trim(reason)) > 0),
 document_filename TEXT,
 document_sha256 TEXT,
 document_mime_type TEXT,
 document_storage_key TEXT,
 document_size_bytes INTEGER CHECK(document_size_bytes IS NULL OR document_size_bytes > 0),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 author_label TEXT,
 is_current INTEGER NOT NULL DEFAULT 1 CHECK(is_current IN (0,1)),
 UNIQUE(report_id,version_number)
);
CREATE UNIQUE INDEX idx_report_one_current_revision
 ON report_revisions(report_id) WHERE is_current=1;
CREATE INDEX idx_report_revisions_org ON report_revisions(organization_id,report_id,version_number);
ALTER TABLE lab_results ADD COLUMN report_revision_id TEXT REFERENCES report_revisions(id) ON DELETE RESTRICT;
INSERT INTO report_revisions(
 id,report_id,organization_id,version_number,revision_kind,reason,
 document_filename,document_sha256,document_mime_type,document_storage_key,document_size_bytes,is_current
)
SELECT lower(hex(randomblob(16))),r.id,r.organization_id,1,'original',
 'Versão inicial migrada automaticamente; metadados históricos preservados.',
 r.document_filename,r.document_sha256,r.document_mime_type,r.document_storage_key,r.document_size_bytes,1
FROM reports r;
UPDATE lab_results SET report_revision_id=(SELECT id FROM report_revisions rr WHERE rr.report_id=lab_results.report_id AND rr.is_current=1);
CREATE INDEX idx_lab_results_revision ON lab_results(report_revision_id);
CREATE TRIGGER trg_report_revisions_no_update
BEFORE UPDATE ON report_revisions
WHEN NOT (
 (
  OLD.is_current=1 AND NEW.is_current=0
  AND NEW.id=OLD.id AND NEW.report_id=OLD.report_id
  AND NEW.organization_id=OLD.organization_id
  AND NEW.version_number=OLD.version_number
  AND NEW.revision_kind=OLD.revision_kind
  AND NEW.reason=OLD.reason AND NEW.created_at=OLD.created_at
  AND COALESCE(NEW.document_filename,'')=COALESCE(OLD.document_filename,'')
  AND COALESCE(NEW.document_sha256,'')=COALESCE(OLD.document_sha256,'')
  AND COALESCE(NEW.document_mime_type,'')=COALESCE(OLD.document_mime_type,'')
  AND COALESCE(NEW.document_storage_key,'')=COALESCE(OLD.document_storage_key,'')
  AND COALESCE(NEW.document_size_bytes,-1)=COALESCE(OLD.document_size_bytes,-1)
  AND COALESCE(NEW.author_label,'')=COALESCE(OLD.author_label,'')
 )
 OR (
  OLD.revision_kind='original' AND OLD.version_number=1
  AND OLD.document_storage_key IS NULL AND NEW.document_storage_key IS NOT NULL
  AND NEW.is_current=1
  AND NEW.id=OLD.id AND NEW.report_id=OLD.report_id
  AND NEW.organization_id=OLD.organization_id
  AND NEW.version_number=OLD.version_number
  AND NEW.revision_kind=OLD.revision_kind
  AND NEW.reason=OLD.reason AND NEW.created_at=OLD.created_at
  AND COALESCE(NEW.author_label,'')=COALESCE(OLD.author_label,'')
 )
)
BEGIN SELECT RAISE(ABORT,'report revision is immutable'); END;
CREATE TRIGGER trg_report_revisions_no_delete
BEFORE DELETE ON report_revisions
BEGIN SELECT RAISE(ABORT,'report revision cannot be deleted'); END;
""";


SCHEMA_V7 = """
-- Catálogo técnico controlado. Nenhum item agronômico é pré-aprovado por padrão.
CREATE TABLE technical_sources(
 id TEXT PRIMARY KEY,
 title TEXT NOT NULL CHECK(length(trim(title))>0),
 institution TEXT,
 authors TEXT,
 edition TEXT,
 publication_year INTEGER CHECK(publication_year IS NULL OR publication_year BETWEEN 1000 AND 2200),
 identifier TEXT,
 url TEXT,
 locator TEXT,
 accessed_at TEXT,
 verification_status TEXT NOT NULL DEFAULT 'unverified'
   CHECK(verification_status IN ('unverified','under_review','verified','rejected')),
 notes TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE matrices(
 id TEXT PRIMARY KEY,
 code TEXT NOT NULL UNIQUE CHECK(length(trim(code))>0),
 name TEXT NOT NULL CHECK(length(trim(name))>0),
 description TEXT,
 status TEXT NOT NULL DEFAULT 'draft'
   CHECK(status IN ('draft','under_review','approved','suspended','obsolete')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE parameters(
 id TEXT PRIMARY KEY,
 code TEXT NOT NULL UNIQUE CHECK(length(trim(code))>0),
 preferred_name TEXT NOT NULL CHECK(length(trim(preferred_name))>0),
 dimension TEXT,
 description TEXT,
 status TEXT NOT NULL DEFAULT 'draft'
   CHECK(status IN ('draft','under_review','approved','suspended','obsolete')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE measurement_units(
 id TEXT PRIMARY KEY,
 code TEXT NOT NULL UNIQUE CHECK(length(trim(code))>0),
 symbol TEXT NOT NULL CHECK(length(trim(symbol))>0),
 name TEXT NOT NULL CHECK(length(trim(name))>0),
 dimension TEXT,
 definition TEXT,
 status TEXT NOT NULL DEFAULT 'draft'
   CHECK(status IN ('draft','under_review','approved','suspended','obsolete')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE analytical_methods(
 id TEXT PRIMARY KEY,
 code TEXT NOT NULL UNIQUE CHECK(length(trim(code))>0),
 name TEXT NOT NULL CHECK(length(trim(name))>0),
 description TEXT,
 source_id TEXT REFERENCES technical_sources(id) ON DELETE RESTRICT,
 version_label TEXT,
 status TEXT NOT NULL DEFAULT 'draft'
   CHECK(status IN ('draft','under_review','approved','suspended','obsolete')),
 limitations TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE analytical_compatibilities(
 id TEXT PRIMARY KEY,
 matrix_id TEXT NOT NULL REFERENCES matrices(id) ON DELETE RESTRICT,
 parameter_id TEXT NOT NULL REFERENCES parameters(id) ON DELETE RESTRICT,
 method_id TEXT NOT NULL REFERENCES analytical_methods(id) ON DELETE RESTRICT,
 input_unit_id TEXT NOT NULL REFERENCES measurement_units(id) ON DELETE RESTRICT,
 normalized_unit_id TEXT REFERENCES measurement_units(id) ON DELETE RESTRICT,
 source_id TEXT REFERENCES technical_sources(id) ON DELETE RESTRICT,
 status TEXT NOT NULL DEFAULT 'draft'
   CHECK(status IN ('draft','under_review','approved','suspended','obsolete')),
 conditions TEXT,
 limitations TEXT,
 reviewer_label TEXT,
 reviewed_at TEXT,
 version_number INTEGER NOT NULL DEFAULT 1 CHECK(version_number>0),
 valid_from TEXT,
 valid_until TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CHECK(valid_until IS NULL OR valid_from IS NULL OR valid_until>=valid_from),
 UNIQUE(matrix_id,parameter_id,method_id,input_unit_id,version_number)
);
CREATE INDEX idx_compatibility_lookup
 ON analytical_compatibilities(matrix_id,parameter_id,method_id,input_unit_id,status);
CREATE INDEX idx_methods_source ON analytical_methods(source_id);
CREATE INDEX idx_compatibility_source ON analytical_compatibilities(source_id);
"""


SCHEMA_V8 = """
-- Associação explícita de um resultado transcrito a uma compatibilidade aprovada.
-- O registro guarda a versão da compatibilidade e não altera o resultado original.
CREATE TABLE lab_result_catalog_links(
 id TEXT PRIMARY KEY,
 organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE RESTRICT,
 lab_result_id TEXT NOT NULL REFERENCES lab_results(id) ON DELETE RESTRICT,
 compatibility_id TEXT NOT NULL REFERENCES analytical_compatibilities(id) ON DELETE RESTRICT,
 compatibility_version INTEGER NOT NULL CHECK(compatibility_version>0),
 status TEXT NOT NULL DEFAULT 'pending_review'
   CHECK(status IN ('pending_review','approved','rejected','superseded')),
 reviewer_label TEXT,
 reviewed_at TEXT,
 reason TEXT NOT NULL CHECK(length(trim(reason))>0),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE UNIQUE INDEX idx_lab_result_one_active_catalog_link
 ON lab_result_catalog_links(lab_result_id)
 WHERE status IN ('pending_review','approved');
CREATE INDEX idx_catalog_links_org ON lab_result_catalog_links(organization_id,lab_result_id);
CREATE TRIGGER trg_catalog_link_scope_insert
BEFORE INSERT ON lab_result_catalog_links
WHEN NOT EXISTS (
 SELECT 1 FROM lab_results lr JOIN reports r ON r.id=lr.report_id
 WHERE lr.id=NEW.lab_result_id AND r.organization_id=NEW.organization_id
)
BEGIN SELECT RAISE(ABORT,'catalog link organization mismatch'); END;
CREATE TRIGGER trg_catalog_link_scope_update
BEFORE UPDATE OF organization_id,lab_result_id ON lab_result_catalog_links
WHEN NOT EXISTS (
 SELECT 1 FROM lab_results lr JOIN reports r ON r.id=lr.report_id
 WHERE lr.id=NEW.lab_result_id AND r.organization_id=NEW.organization_id
)
BEGIN SELECT RAISE(ABORT,'catalog link organization mismatch'); END;
CREATE TRIGGER trg_catalog_link_compatibility_version_insert
BEFORE INSERT ON lab_result_catalog_links
WHEN NOT EXISTS (
 SELECT 1 FROM analytical_compatibilities ac
 WHERE ac.id=NEW.compatibility_id AND ac.version_number=NEW.compatibility_version
)
BEGIN SELECT RAISE(ABORT,'catalog compatibility version mismatch'); END;
"""


SCHEMA_V9 = """
-- Regras de conversão explícitas; nenhum código/fórmula executável é armazenado.
CREATE TABLE unit_conversion_rules(
 id TEXT PRIMARY KEY,
 source_unit_id TEXT NOT NULL REFERENCES measurement_units(id) ON DELETE RESTRICT,
 target_unit_id TEXT NOT NULL REFERENCES measurement_units(id) ON DELETE RESTRICT,
 factor_decimal TEXT NOT NULL,
 offset_decimal TEXT NOT NULL DEFAULT '0',
 source_id TEXT NOT NULL REFERENCES technical_sources(id) ON DELETE RESTRICT,
 version_number INTEGER NOT NULL DEFAULT 1 CHECK(version_number>0),
 status TEXT NOT NULL DEFAULT 'draft' CHECK(status IN ('draft','approved','rejected','suspended','obsolete')),
 reviewer_label TEXT,
 reviewed_at TEXT,
 valid_from TEXT,
 valid_until TEXT,
 reason TEXT NOT NULL CHECK(length(trim(reason))>0),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CHECK(valid_until IS NULL OR valid_from IS NULL OR valid_until>=valid_from),
 UNIQUE(source_unit_id,target_unit_id,version_number)
);
CREATE TABLE lab_result_normalizations(
 id TEXT PRIMARY KEY,
 organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE RESTRICT,
 lab_result_id TEXT NOT NULL REFERENCES lab_results(id) ON DELETE RESTRICT,
 catalog_link_id TEXT NOT NULL REFERENCES lab_result_catalog_links(id) ON DELETE RESTRICT,
 conversion_rule_id TEXT REFERENCES unit_conversion_rules(id) ON DELETE RESTRICT,
 conversion_rule_version INTEGER,
 original_value_text TEXT NOT NULL,
 original_unit_text TEXT,
 normalized_value_decimal TEXT NOT NULL,
 normalized_unit_id TEXT NOT NULL REFERENCES measurement_units(id) ON DELETE RESTRICT,
 status TEXT NOT NULL DEFAULT 'pending_review' CHECK(status IN ('pending_review','approved','rejected','superseded')),
 reviewer_label TEXT,
 reviewed_at TEXT,
 reason TEXT NOT NULL CHECK(length(trim(reason))>0),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CHECK((conversion_rule_id IS NULL AND conversion_rule_version IS NULL) OR
       (conversion_rule_id IS NOT NULL AND conversion_rule_version IS NOT NULL))
);
CREATE UNIQUE INDEX idx_normalization_one_active
 ON lab_result_normalizations(lab_result_id)
 WHERE status IN ('pending_review','approved');
CREATE INDEX idx_normalizations_org ON lab_result_normalizations(organization_id,lab_result_id);
CREATE TRIGGER trg_normalization_scope_insert
BEFORE INSERT ON lab_result_normalizations
WHEN NOT EXISTS (
 SELECT 1 FROM lab_result_catalog_links l
 WHERE l.id=NEW.catalog_link_id AND l.lab_result_id=NEW.lab_result_id
 AND l.organization_id=NEW.organization_id AND l.status='approved'
)
BEGIN SELECT RAISE(ABORT,'normalization requires approved catalog link in same organization'); END;
CREATE TRIGGER trg_normalization_rule_version_insert
BEFORE INSERT ON lab_result_normalizations
WHEN NEW.conversion_rule_id IS NOT NULL AND NOT EXISTS (
 SELECT 1 FROM unit_conversion_rules cr
 WHERE cr.id=NEW.conversion_rule_id AND cr.version_number=NEW.conversion_rule_version
)
BEGIN SELECT RAISE(ABORT,'conversion rule version mismatch'); END;
"""


SCHEMA_V10 = """
-- Histórico append-only das verificações de fontes técnicas.
CREATE TABLE technical_source_reviews(
 id TEXT PRIMARY KEY,
 source_id TEXT NOT NULL REFERENCES technical_sources(id) ON DELETE RESTRICT,
 verification_status TEXT NOT NULL CHECK(verification_status IN ('under_review','verified','rejected')),
 reviewer_label TEXT NOT NULL CHECK(length(trim(reviewer_label))>0),
 reason TEXT NOT NULL CHECK(length(trim(reason))>0),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_technical_source_reviews_source
 ON technical_source_reviews(source_id,created_at);
CREATE TRIGGER trg_source_reviews_no_update
BEFORE UPDATE ON technical_source_reviews
BEGIN SELECT RAISE(ABORT,'technical source reviews are immutable'); END;
CREATE TRIGGER trg_source_reviews_no_delete
BEFORE DELETE ON technical_source_reviews
BEGIN SELECT RAISE(ABORT,'technical source reviews are immutable'); END;
"""


SCHEMA_V11 = """
-- Associa vínculos de amostra à versão do laudo e preserva o ciclo substituído.
ALTER TABLE report_samples ADD COLUMN report_revision_id TEXT
    REFERENCES report_revisions(id) ON DELETE RESTRICT;
UPDATE report_samples
SET report_revision_id=(
    SELECT id FROM report_revisions rr
    WHERE rr.report_id=report_samples.report_id AND rr.is_current=1
);

ALTER TABLE lab_results ADD COLUMN record_status TEXT NOT NULL DEFAULT 'active'
    CHECK(record_status IN ('active','superseded'));

CREATE TABLE report_sample_link_history(
 id TEXT PRIMARY KEY,
 report_id TEXT NOT NULL REFERENCES reports(id) ON DELETE RESTRICT,
 sample_id TEXT NOT NULL REFERENCES samples(id) ON DELETE RESTRICT,
 report_revision_id TEXT NOT NULL REFERENCES report_revisions(id) ON DELETE RESTRICT,
 laboratory_sample_label TEXT,
 link_status TEXT NOT NULL CHECK(link_status IN ('pending','confirmed','rejected')),
 record_status TEXT NOT NULL DEFAULT 'superseded' CHECK(record_status='superseded'),
 archived_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_report_sample_link_history_report
 ON report_sample_link_history(report_id,report_revision_id);

DROP TRIGGER trg_report_sample_protect_results_delete;
CREATE TRIGGER trg_report_sample_protect_results_delete
BEFORE DELETE ON report_samples
WHEN EXISTS (
 SELECT 1 FROM lab_results lr
 WHERE lr.report_id=OLD.report_id AND lr.sample_id=OLD.sample_id
 AND lr.record_status='active'
)
BEGIN SELECT RAISE(ABORT, 'active lab results prevent report/sample link deletion'); END;

CREATE TRIGGER trg_report_sample_current_revision_insert
BEFORE INSERT ON report_samples
WHEN NEW.report_revision_id IS NULL OR NOT EXISTS (
 SELECT 1 FROM reports r JOIN report_revisions rr ON rr.report_id=r.id
 WHERE r.id=NEW.report_id AND rr.id=NEW.report_revision_id AND rr.is_current=1
)
BEGIN SELECT RAISE(ABORT,'report/sample link must belong to current report revision'); END;

CREATE TRIGGER trg_report_sample_current_revision_update
BEFORE UPDATE OF report_id,report_revision_id ON report_samples
WHEN NEW.report_revision_id IS NULL OR NOT EXISTS (
 SELECT 1 FROM reports r JOIN report_revisions rr ON rr.report_id=r.id
 WHERE r.id=NEW.report_id AND rr.id=NEW.report_revision_id AND rr.is_current=1
)
BEGIN SELECT RAISE(ABORT,'report/sample link must belong to current report revision'); END;

CREATE TRIGGER trg_lab_result_current_revision_insert
BEFORE INSERT ON lab_results
WHEN NEW.report_revision_id IS NULL OR NOT EXISTS (
 SELECT 1 FROM reports r
 JOIN report_revisions rr ON rr.report_id=r.id
 JOIN report_samples rs ON rs.report_id=r.id AND rs.sample_id=NEW.sample_id
 WHERE r.id=NEW.report_id AND rr.id=NEW.report_revision_id AND rr.is_current=1
 AND rs.report_revision_id=rr.id AND rs.link_status='confirmed'
)
BEGIN SELECT RAISE(ABORT,'lab result must belong to current report revision and confirmed link'); END;

CREATE TRIGGER trg_lab_result_superseded_immutable_update
BEFORE UPDATE ON lab_results
WHEN OLD.record_status='superseded'
BEGIN SELECT RAISE(ABORT,'superseded lab results are immutable'); END;

CREATE TRIGGER trg_lab_result_superseded_immutable_delete
BEFORE DELETE ON lab_results
WHEN OLD.record_status='superseded'
BEGIN SELECT RAISE(ABORT,'superseded lab results cannot be deleted'); END;

CREATE TRIGGER trg_report_sample_link_history_no_update
BEFORE UPDATE ON report_sample_link_history
BEGIN SELECT RAISE(ABORT,'superseded report/sample links are immutable'); END;

CREATE TRIGGER trg_report_sample_link_history_no_delete
BEFORE DELETE ON report_sample_link_history
BEGIN SELECT RAISE(ABORT,'superseded report/sample links cannot be deleted'); END;

CREATE TRIGGER trg_catalog_link_active_result_insert
BEFORE INSERT ON lab_result_catalog_links
WHEN NOT EXISTS (
 SELECT 1 FROM lab_results lr
 WHERE lr.id=NEW.lab_result_id AND lr.record_status='active'
)
BEGIN SELECT RAISE(ABORT,'catalog link requires an active lab result'); END;

CREATE TRIGGER trg_catalog_link_active_result_update
BEFORE UPDATE OF status,lab_result_id ON lab_result_catalog_links
WHEN NEW.status IN ('pending_review','approved') AND NOT EXISTS (
 SELECT 1 FROM lab_results lr
 WHERE lr.id=NEW.lab_result_id AND lr.record_status='active'
)
BEGIN SELECT RAISE(ABORT,'catalog link requires an active lab result'); END;

CREATE TRIGGER trg_normalization_active_result_insert
BEFORE INSERT ON lab_result_normalizations
WHEN NOT EXISTS (
 SELECT 1 FROM lab_results lr
 WHERE lr.id=NEW.lab_result_id AND lr.record_status='active'
)
BEGIN SELECT RAISE(ABORT,'normalization requires an active lab result'); END;

CREATE TRIGGER trg_normalization_active_result_update
BEFORE UPDATE OF status,lab_result_id ON lab_result_normalizations
WHEN NEW.status IN ('pending_review','approved') AND NOT EXISTS (
 SELECT 1 FROM lab_results lr
 WHERE lr.id=NEW.lab_result_id AND lr.record_status='active'
)
BEGIN SELECT RAISE(ABORT,'normalization requires an active lab result'); END;
""";


SCHEMA_V12 = """
-- Um rótulo do laboratório identifica uma única amostra dentro do laudo.
CREATE TRIGGER trg_report_sample_label_unique_insert
BEFORE INSERT ON report_samples
WHEN NEW.laboratory_sample_label IS NOT NULL
 AND length(trim(NEW.laboratory_sample_label))>0
 AND EXISTS (
  SELECT 1 FROM report_samples rs
  WHERE rs.report_id=NEW.report_id
    AND rs.sample_id<>NEW.sample_id
    AND lower(trim(rs.laboratory_sample_label))=lower(trim(NEW.laboratory_sample_label))
 )
BEGIN SELECT RAISE(ABORT,'laboratory sample label already assigned in this report'); END;

CREATE TRIGGER trg_report_sample_label_unique_update
BEFORE UPDATE OF report_id,sample_id,laboratory_sample_label ON report_samples
WHEN NEW.laboratory_sample_label IS NOT NULL
 AND length(trim(NEW.laboratory_sample_label))>0
 AND EXISTS (
  SELECT 1 FROM report_samples rs
  WHERE rs.report_id=NEW.report_id
    AND rs.sample_id<>OLD.sample_id
    AND rs.sample_id<>NEW.sample_id
    AND lower(trim(rs.laboratory_sample_label))=lower(trim(NEW.laboratory_sample_label))
 )
BEGIN SELECT RAISE(ABORT,'laboratory sample label already assigned in this report'); END;
""";


SCHEMA_V13 = """
ALTER TABLE audit_events ADD COLUMN actor_label TEXT;
ALTER TABLE audit_events ADD COLUMN before_json TEXT;
ALTER TABLE audit_events ADD COLUMN after_json TEXT;

CREATE TRIGGER trg_audit_events_no_update
BEFORE UPDATE ON audit_events
BEGIN SELECT RAISE(ABORT,'audit events are immutable'); END;

CREATE TRIGGER trg_audit_events_no_delete
BEFORE DELETE ON audit_events
BEGIN SELECT RAISE(ABORT,'audit events cannot be deleted'); END;

CREATE TRIGGER trg_lab_results_original_immutable_update
BEFORE UPDATE OF report_id,sample_id,report_revision_id,
 original_parameter_label,original_value_text,original_unit_text,created_at
ON lab_results
BEGIN SELECT RAISE(ABORT,'original laboratory result fields are immutable'); END;

CREATE TRIGGER trg_lab_results_no_delete
BEFORE DELETE ON lab_results
BEGIN SELECT RAISE(ABORT,'laboratory results cannot be deleted'); END;
""";


SCHEMA_V14 = """
ALTER TABLE analytical_compatibilities ADD COLUMN review_decision TEXT
    CHECK(review_decision IN ('approved','rejected'));
UPDATE analytical_compatibilities
SET review_decision='approved'
WHERE status='approved' AND reviewer_label IS NOT NULL;
""";


SCHEMA_V15 = """
ALTER TABLE unit_conversion_rules ADD COLUMN parameter_id TEXT
    REFERENCES parameters(id) ON DELETE RESTRICT;
CREATE INDEX idx_unit_conversion_rules_parameter
    ON unit_conversion_rules(parameter_id);

CREATE TRIGGER trg_unit_conversion_parameter_required_insert
BEFORE INSERT ON unit_conversion_rules
WHEN NEW.parameter_id IS NULL OR NOT EXISTS (
 SELECT 1 FROM parameters p
 JOIN measurement_units su ON su.id=NEW.source_unit_id
 JOIN measurement_units tu ON tu.id=NEW.target_unit_id
 WHERE p.id=NEW.parameter_id
 AND p.dimension IN (
  'dimensionless','mass_concentration','molar_concentration','charge_concentration',
  'mass_fraction','volume_fraction','length','area','volume','mass','time',
  'temperature','pressure','electrical_conductivity'
 )
 AND su.dimension=p.dimension AND tu.dimension=p.dimension
)
BEGIN SELECT RAISE(ABORT,'conversion rule must be linked to a parameter with matching unit dimensions'); END;

CREATE TRIGGER trg_unit_conversion_parameter_required_update
BEFORE UPDATE OF parameter_id,source_unit_id,target_unit_id ON unit_conversion_rules
WHEN NEW.parameter_id IS NULL OR NOT EXISTS (
 SELECT 1 FROM parameters p
 JOIN measurement_units su ON su.id=NEW.source_unit_id
 JOIN measurement_units tu ON tu.id=NEW.target_unit_id
 WHERE p.id=NEW.parameter_id
 AND p.dimension IS NOT NULL AND length(trim(p.dimension))>0
 AND su.dimension=p.dimension AND tu.dimension=p.dimension
)
BEGIN SELECT RAISE(ABORT,'conversion rule must be linked to a parameter with matching unit dimensions'); END;

CREATE TRIGGER trg_parameter_dimension_control_insert
BEFORE INSERT ON parameters
WHEN NEW.dimension IS NULL OR NEW.dimension NOT IN (
 'dimensionless','mass_concentration','molar_concentration','charge_concentration',
 'mass_fraction','volume_fraction','length','area','volume','mass','time',
 'temperature','pressure','electrical_conductivity'
)
BEGIN SELECT RAISE(ABORT,'parameter dimension is required and controlled'); END;

CREATE TRIGGER trg_parameter_dimension_control_update
BEFORE UPDATE OF dimension ON parameters
WHEN NEW.dimension IS NULL OR NEW.dimension NOT IN (
 'dimensionless','mass_concentration','molar_concentration','charge_concentration',
 'mass_fraction','volume_fraction','length','area','volume','mass','time',
 'temperature','pressure','electrical_conductivity'
)
BEGIN SELECT RAISE(ABORT,'parameter dimension is required and controlled'); END;

CREATE TRIGGER trg_unit_dimension_control_insert
BEFORE INSERT ON measurement_units
WHEN NEW.dimension IS NULL OR NEW.dimension NOT IN (
 'dimensionless','mass_concentration','molar_concentration','charge_concentration',
 'mass_fraction','volume_fraction','length','area','volume','mass','time',
 'temperature','pressure','electrical_conductivity'
)
BEGIN SELECT RAISE(ABORT,'unit dimension is required and controlled'); END;

CREATE TRIGGER trg_unit_dimension_control_update
BEFORE UPDATE OF dimension ON measurement_units
WHEN NEW.dimension IS NULL OR NEW.dimension NOT IN (
 'dimensionless','mass_concentration','molar_concentration','charge_concentration',
 'mass_fraction','volume_fraction','length','area','volume','mass','time',
 'temperature','pressure','electrical_conductivity'
)
BEGIN SELECT RAISE(ABORT,'unit dimension is required and controlled'); END;
""";


SCHEMA_V16 = """
-- Resultados substituídos não devem impedir a revisão do vínculo da versão atual.
DROP TRIGGER IF EXISTS trg_report_sample_protect_results_update;
CREATE TRIGGER trg_report_sample_protect_results_update
BEFORE UPDATE OF report_id,sample_id,link_status ON report_samples
WHEN EXISTS (
 SELECT 1 FROM lab_results lr
 WHERE lr.report_id=OLD.report_id AND lr.sample_id=OLD.sample_id
 AND lr.record_status='active'
)
 AND (NEW.report_id<>OLD.report_id OR NEW.sample_id<>OLD.sample_id OR NEW.link_status<>'confirmed')
BEGIN SELECT RAISE(ABORT, 'active lab results prevent report/sample link changes'); END;
""";


SCHEMA_V17 = """
-- Reconcilia laudos encerrados cujos resultados/vínculos continuam ligados
-- a uma revisão documental substituída em bancos anteriores.
CREATE TEMP TABLE _reports_requiring_reconciliation AS
SELECT DISTINCT r.id AS report_id
FROM reports r
WHERE r.status IN ('accepted','rejected')
AND (
    NOT EXISTS (
        SELECT 1 FROM report_revisions current_revision
        WHERE current_revision.report_id=r.id AND current_revision.is_current=1
    )
    OR EXISTS (
        SELECT 1 FROM lab_results lr
        WHERE lr.report_id=r.id AND lr.record_status='active'
          AND lr.report_revision_id IS NOT (
            SELECT current_revision.id FROM report_revisions current_revision
            WHERE current_revision.report_id=r.id AND current_revision.is_current=1
          )
    )
    OR EXISTS (
        SELECT 1 FROM report_samples rs
        WHERE rs.report_id=r.id
          AND rs.report_revision_id IS NOT (
            SELECT current_revision.id FROM report_revisions current_revision
            WHERE current_revision.report_id=r.id AND current_revision.is_current=1
          )
    )
);

INSERT INTO report_sample_link_history(
    id,report_id,sample_id,report_revision_id,laboratory_sample_label,link_status
)
SELECT lower(hex(randomblob(16))),rs.report_id,rs.sample_id,rs.report_revision_id,
       rs.laboratory_sample_label,rs.link_status
FROM report_samples rs
JOIN _reports_requiring_reconciliation pending ON pending.report_id=rs.report_id
WHERE rs.report_revision_id IS NOT NULL;

UPDATE lab_result_normalizations
SET status='superseded'
WHERE status IN ('pending_review','approved')
  AND lab_result_id IN (
    SELECT lr.id FROM lab_results lr
    JOIN _reports_requiring_reconciliation pending ON pending.report_id=lr.report_id
  );

UPDATE lab_result_catalog_links
SET status='superseded'
WHERE status IN ('pending_review','approved')
  AND lab_result_id IN (
    SELECT lr.id FROM lab_results lr
    JOIN _reports_requiring_reconciliation pending ON pending.report_id=lr.report_id
  );

UPDATE lab_results
SET record_status='superseded'
WHERE record_status='active'
  AND report_id IN (SELECT report_id FROM _reports_requiring_reconciliation);

DELETE FROM report_samples
WHERE report_id IN (SELECT report_id FROM _reports_requiring_reconciliation);

UPDATE reports
SET status='pending_review',reviewed_at=NULL,
    review_notes=CASE
      WHEN review_notes IS NULL OR trim(review_notes)=''
      THEN 'Reaberto automaticamente na migração v17: revisar vínculos e resultados da versão documental vigente.'
      ELSE review_notes || char(10) ||
           'Reaberto automaticamente na migração v17: revisar vínculos e resultados da versão documental vigente.'
    END
WHERE id IN (SELECT report_id FROM _reports_requiring_reconciliation);

INSERT INTO audit_events(
    id,organization_id,entity_type,entity_id,action,reason,actor_label
)
SELECT lower(hex(randomblob(16))),r.organization_id,'report',r.id,
       'migration_reconciliation',
       'Laudo reaberto porque havia resultados ou vínculos ligados a revisão documental substituída.',
       'Migração automática v17'
FROM reports r
JOIN _reports_requiring_reconciliation pending ON pending.report_id=r.id;

DROP TABLE _reports_requiring_reconciliation;
""";


SCHEMA_V18 = """
-- Permite arquivamento lógico de amostras sem apagar vínculos ou histórico.
ALTER TABLE samples ADD COLUMN status TEXT NOT NULL DEFAULT 'active'
    CHECK(status IN ('active','inactive','archived'));
CREATE INDEX idx_samples_status ON samples(organization_id,status);
""";
