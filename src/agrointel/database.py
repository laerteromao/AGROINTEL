"""SQLite local com caminho estável, chaves estrangeiras e migrações."""
import os
import sqlite3
from contextvars import ContextVar
from pathlib import Path
from contextlib import contextmanager

ROOT = Path(__file__).resolve().parents[2]
DB_NAME = "agrointel_mvp.db"
SCHEMA_VERSION = 16

def database_path():
    raw = os.environ.get("AGROINTEL_DATA_DIR")
    folder = Path(raw).expanduser().resolve() if raw else ROOT / "data"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / DB_NAME

def connect():
    db = sqlite3.connect(database_path(), timeout=15)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA busy_timeout=15000")
    db.execute("PRAGMA journal_mode=WAL")
    return db

_CURRENT_ACTOR_ID = ContextVar("agrointel_current_actor_id", default=None)


def set_current_actor(user_id):
    """Define o usuário autenticado para auditoria das transações desta sessão/thread."""
    if user_id is not None and not isinstance(user_id, str):
        raise TypeError("O identificador do ator deve ser texto ou None.")
    _CURRENT_ACTOR_ID.set(user_id)


def current_actor_id():
    return _CURRENT_ACTOR_ID.get()


@contextmanager
def transaction():
    db = connect()
    db.create_function("current_actor_id", 0, current_actor_id)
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
-- Revisões append-only para estados de itens técnicos e compatibilidades.
ALTER TABLE matrices ADD COLUMN reviewer_label TEXT;
ALTER TABLE matrices ADD COLUMN review_reason TEXT;
ALTER TABLE matrices ADD COLUMN version_number INTEGER NOT NULL DEFAULT 1 CHECK(version_number>0);
ALTER TABLE parameters ADD COLUMN reviewer_label TEXT;
ALTER TABLE parameters ADD COLUMN review_reason TEXT;
ALTER TABLE parameters ADD COLUMN version_number INTEGER NOT NULL DEFAULT 1 CHECK(version_number>0);
ALTER TABLE measurement_units ADD COLUMN reviewer_label TEXT;
ALTER TABLE measurement_units ADD COLUMN review_reason TEXT;
ALTER TABLE measurement_units ADD COLUMN version_number INTEGER NOT NULL DEFAULT 1 CHECK(version_number>0);
ALTER TABLE analytical_methods ADD COLUMN reviewer_label TEXT;
ALTER TABLE analytical_methods ADD COLUMN review_reason TEXT;
ALTER TABLE analytical_methods ADD COLUMN version_number INTEGER NOT NULL DEFAULT 1 CHECK(version_number>0);
ALTER TABLE analytical_compatibilities ADD COLUMN review_reason TEXT;

CREATE TABLE catalog_item_reviews(
 id TEXT PRIMARY KEY,
 entity_type TEXT NOT NULL CHECK(entity_type IN ('matrices','parameters','measurement_units','analytical_methods')),
 entity_id TEXT NOT NULL,
 previous_status TEXT NOT NULL,
 new_status TEXT NOT NULL,
 version_number INTEGER NOT NULL CHECK(version_number>0),
 reviewer_label TEXT NOT NULL CHECK(length(trim(reviewer_label))>0),
 reason TEXT NOT NULL CHECK(length(trim(reason))>0),
 snapshot_json TEXT NOT NULL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_catalog_item_reviews_entity
 ON catalog_item_reviews(entity_type,entity_id,created_at);

CREATE TABLE analytical_compatibility_reviews(
 id TEXT PRIMARY KEY,
 compatibility_id TEXT NOT NULL REFERENCES analytical_compatibilities(id) ON DELETE RESTRICT,
 previous_status TEXT NOT NULL,
 new_status TEXT NOT NULL,
 version_number INTEGER NOT NULL CHECK(version_number>0),
 reviewer_label TEXT NOT NULL CHECK(length(trim(reviewer_label))>0),
 reason TEXT NOT NULL CHECK(length(trim(reason))>0),
 snapshot_json TEXT NOT NULL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_compatibility_reviews_entity
 ON analytical_compatibility_reviews(compatibility_id,created_at);

CREATE TRIGGER trg_catalog_item_review_matrices
AFTER UPDATE OF status ON matrices WHEN OLD.status<>NEW.status
BEGIN
 INSERT INTO catalog_item_reviews(id,entity_type,entity_id,previous_status,new_status,version_number,reviewer_label,reason,snapshot_json)
 VALUES(lower(hex(randomblob(16))),'matrices',NEW.id,OLD.status,NEW.status,NEW.version_number,NEW.reviewer_label,NEW.review_reason,
 json_object('code',NEW.code,'name',NEW.name,'description',NEW.description,'version_number',NEW.version_number));
END;
CREATE TRIGGER trg_catalog_item_review_parameters
AFTER UPDATE OF status ON parameters WHEN OLD.status<>NEW.status
BEGIN
 INSERT INTO catalog_item_reviews(id,entity_type,entity_id,previous_status,new_status,version_number,reviewer_label,reason,snapshot_json)
 VALUES(lower(hex(randomblob(16))),'parameters',NEW.id,OLD.status,NEW.status,NEW.version_number,NEW.reviewer_label,NEW.review_reason,
 json_object('code',NEW.code,'preferred_name',NEW.preferred_name,'dimension',NEW.dimension,'description',NEW.description,'version_number',NEW.version_number));
END;
CREATE TRIGGER trg_catalog_item_review_units
AFTER UPDATE OF status ON measurement_units WHEN OLD.status<>NEW.status
BEGIN
 INSERT INTO catalog_item_reviews(id,entity_type,entity_id,previous_status,new_status,version_number,reviewer_label,reason,snapshot_json)
 VALUES(lower(hex(randomblob(16))),'measurement_units',NEW.id,OLD.status,NEW.status,NEW.version_number,NEW.reviewer_label,NEW.review_reason,
 json_object('code',NEW.code,'symbol',NEW.symbol,'name',NEW.name,'dimension',NEW.dimension,'definition',NEW.definition,'version_number',NEW.version_number));
END;
CREATE TRIGGER trg_catalog_item_review_methods
AFTER UPDATE OF status ON analytical_methods WHEN OLD.status<>NEW.status
BEGIN
 INSERT INTO catalog_item_reviews(id,entity_type,entity_id,previous_status,new_status,version_number,reviewer_label,reason,snapshot_json)
 VALUES(lower(hex(randomblob(16))),'analytical_methods',NEW.id,OLD.status,NEW.status,NEW.version_number,NEW.reviewer_label,NEW.review_reason,
 json_object('code',NEW.code,'name',NEW.name,'description',NEW.description,'source_id',NEW.source_id,'version_label',NEW.version_label,'limitations',NEW.limitations,'version_number',NEW.version_number));
END;

CREATE TRIGGER trg_catalog_status_requires_review_matrices
BEFORE UPDATE OF status ON matrices WHEN OLD.status<>NEW.status AND
 (NEW.reviewer_label IS NULL OR length(trim(NEW.reviewer_label))=0 OR NEW.review_reason IS NULL OR length(trim(NEW.review_reason))=0)
BEGIN SELECT RAISE(ABORT,'catalog status change requires reviewer and reason'); END;
CREATE TRIGGER trg_catalog_status_requires_review_parameters
BEFORE UPDATE OF status ON parameters WHEN OLD.status<>NEW.status AND
 (NEW.reviewer_label IS NULL OR length(trim(NEW.reviewer_label))=0 OR NEW.review_reason IS NULL OR length(trim(NEW.review_reason))=0)
BEGIN SELECT RAISE(ABORT,'catalog status change requires reviewer and reason'); END;
CREATE TRIGGER trg_catalog_status_requires_review_units
BEFORE UPDATE OF status ON measurement_units WHEN OLD.status<>NEW.status AND
 (NEW.reviewer_label IS NULL OR length(trim(NEW.reviewer_label))=0 OR NEW.review_reason IS NULL OR length(trim(NEW.review_reason))=0)
BEGIN SELECT RAISE(ABORT,'catalog status change requires reviewer and reason'); END;
CREATE TRIGGER trg_catalog_status_requires_review_methods
BEFORE UPDATE OF status ON analytical_methods WHEN OLD.status<>NEW.status AND
 (NEW.reviewer_label IS NULL OR length(trim(NEW.reviewer_label))=0 OR NEW.review_reason IS NULL OR length(trim(NEW.review_reason))=0)
BEGIN SELECT RAISE(ABORT,'catalog status change requires reviewer and reason'); END;

CREATE TRIGGER trg_method_approval_requires_verified_source
BEFORE UPDATE OF status ON analytical_methods WHEN NEW.status='approved' AND OLD.status<>'approved'
AND NOT EXISTS(SELECT 1 FROM technical_sources s WHERE s.id=NEW.source_id AND s.verification_status='verified')
BEGIN SELECT RAISE(ABORT,'method approval requires verified technical source'); END;

CREATE TRIGGER trg_compatibility_review_requires_reason
BEFORE UPDATE OF status ON analytical_compatibilities WHEN OLD.status<>NEW.status AND
 (NEW.reviewer_label IS NULL OR length(trim(NEW.reviewer_label))=0 OR NEW.review_reason IS NULL OR length(trim(NEW.review_reason))=0)
BEGIN SELECT RAISE(ABORT,'compatibility review requires reviewer and reason'); END;
CREATE TRIGGER trg_compatibility_approval_requires_valid_items
BEFORE UPDATE OF status ON analytical_compatibilities WHEN NEW.status='approved' AND OLD.status<>'approved'
AND (
 NOT EXISTS(SELECT 1 FROM matrices WHERE id=NEW.matrix_id AND status='approved') OR
 NOT EXISTS(SELECT 1 FROM parameters WHERE id=NEW.parameter_id AND status='approved') OR
 NOT EXISTS(SELECT 1 FROM analytical_methods WHERE id=NEW.method_id AND status='approved') OR
 NOT EXISTS(SELECT 1 FROM measurement_units WHERE id=NEW.input_unit_id AND status='approved') OR
 NOT EXISTS(SELECT 1 FROM technical_sources WHERE id=COALESCE(NEW.source_id,(SELECT source_id FROM analytical_methods WHERE id=NEW.method_id)) AND verification_status='verified')
)
BEGIN SELECT RAISE(ABORT,'compatibility approval requires approved catalog items and verified source'); END;
CREATE TRIGGER trg_compatibility_review_history
AFTER UPDATE OF status ON analytical_compatibilities WHEN OLD.status<>NEW.status
BEGIN
 INSERT INTO analytical_compatibility_reviews(id,compatibility_id,previous_status,new_status,version_number,reviewer_label,reason,snapshot_json)
 VALUES(lower(hex(randomblob(16))),NEW.id,OLD.status,NEW.status,NEW.version_number,NEW.reviewer_label,NEW.review_reason,
 json_object('matrix_id',NEW.matrix_id,'parameter_id',NEW.parameter_id,'method_id',NEW.method_id,'input_unit_id',NEW.input_unit_id,'normalized_unit_id',NEW.normalized_unit_id,'source_id',NEW.source_id,'conditions',NEW.conditions,'limitations',NEW.limitations,'version_number',NEW.version_number,'valid_from',NEW.valid_from,'valid_until',NEW.valid_until));
END;

CREATE TRIGGER trg_catalog_item_reviews_no_update BEFORE UPDATE ON catalog_item_reviews
BEGIN SELECT RAISE(ABORT,'catalog item review history is immutable'); END;
CREATE TRIGGER trg_catalog_item_reviews_no_delete BEFORE DELETE ON catalog_item_reviews
BEGIN SELECT RAISE(ABORT,'catalog item review history is immutable'); END;
CREATE TRIGGER trg_compatibility_reviews_no_update BEFORE UPDATE ON analytical_compatibility_reviews
BEGIN SELECT RAISE(ABORT,'compatibility review history is immutable'); END;
CREATE TRIGGER trg_compatibility_reviews_no_delete BEFORE DELETE ON analytical_compatibility_reviews
BEGIN SELECT RAISE(ABORT,'compatibility review history is immutable'); END;

CREATE TRIGGER trg_approved_matrix_metadata_locked
BEFORE UPDATE OF code,name,description ON matrices WHEN OLD.status IN ('approved','suspended','obsolete')
AND (NEW.code<>OLD.code OR NEW.name<>OLD.name OR COALESCE(NEW.description,'')<>COALESCE(OLD.description,''))
BEGIN SELECT RAISE(ABORT,'approved catalog item metadata is immutable; create a new version'); END;
CREATE TRIGGER trg_approved_parameter_metadata_locked
BEFORE UPDATE OF code,preferred_name,dimension,description ON parameters WHEN OLD.status IN ('approved','suspended','obsolete')
AND (NEW.code<>OLD.code OR NEW.preferred_name<>OLD.preferred_name OR COALESCE(NEW.dimension,'')<>COALESCE(OLD.dimension,'') OR COALESCE(NEW.description,'')<>COALESCE(OLD.description,''))
BEGIN SELECT RAISE(ABORT,'approved catalog item metadata is immutable; create a new version'); END;
CREATE TRIGGER trg_approved_unit_metadata_locked
BEFORE UPDATE OF code,symbol,name,dimension,definition ON measurement_units WHEN OLD.status IN ('approved','suspended','obsolete')
AND (NEW.code<>OLD.code OR NEW.symbol<>OLD.symbol OR NEW.name<>OLD.name OR COALESCE(NEW.dimension,'')<>COALESCE(OLD.dimension,'') OR COALESCE(NEW.definition,'')<>COALESCE(OLD.definition,''))
BEGIN SELECT RAISE(ABORT,'approved catalog item metadata is immutable; create a new version'); END;
CREATE TRIGGER trg_approved_method_metadata_locked
BEFORE UPDATE OF code,name,description,source_id,version_label,limitations ON analytical_methods WHEN OLD.status IN ('approved','suspended','obsolete')
AND (NEW.code<>OLD.code OR NEW.name<>OLD.name OR COALESCE(NEW.description,'')<>COALESCE(OLD.description,'') OR COALESCE(NEW.source_id,'')<>COALESCE(OLD.source_id,'') OR COALESCE(NEW.version_label,'')<>COALESCE(OLD.version_label,'') OR COALESCE(NEW.limitations,'')<>COALESCE(OLD.limitations,''))
BEGIN SELECT RAISE(ABORT,'approved catalog item metadata is immutable; create a new version'); END;
CREATE TRIGGER trg_approved_compatibility_metadata_locked
BEFORE UPDATE OF matrix_id,parameter_id,method_id,input_unit_id,normalized_unit_id,source_id,conditions,limitations,version_number,valid_from,valid_until
ON analytical_compatibilities WHEN OLD.status IN ('approved','suspended','obsolete')
AND (NEW.matrix_id<>OLD.matrix_id OR NEW.parameter_id<>OLD.parameter_id OR NEW.method_id<>OLD.method_id OR NEW.input_unit_id<>OLD.input_unit_id OR COALESCE(NEW.normalized_unit_id,'')<>COALESCE(OLD.normalized_unit_id,'') OR COALESCE(NEW.source_id,'')<>COALESCE(OLD.source_id,'') OR COALESCE(NEW.conditions,'')<>COALESCE(OLD.conditions,'') OR COALESCE(NEW.limitations,'')<>COALESCE(OLD.limitations,'') OR NEW.version_number<>OLD.version_number OR COALESCE(NEW.valid_from,'')<>COALESCE(OLD.valid_from,'') OR COALESCE(NEW.valid_until,'')<>COALESCE(OLD.valid_until,''))
BEGIN SELECT RAISE(ABORT,'approved compatibility metadata is immutable; create a new version'); END;

-- Metadados de auditoria não podem ser reescritos depois da decisão final.
CREATE TRIGGER trg_catalog_review_metadata_locked_matrices
BEFORE UPDATE OF reviewer_label,review_reason,version_number ON matrices
WHEN OLD.status IN ('approved','suspended','obsolete') AND NEW.status=OLD.status
AND (COALESCE(NEW.reviewer_label,'')<>COALESCE(OLD.reviewer_label,'') OR COALESCE(NEW.review_reason,'')<>COALESCE(OLD.review_reason,'') OR NEW.version_number<>OLD.version_number)
BEGIN SELECT RAISE(ABORT,'approved catalog review metadata is immutable'); END;
CREATE TRIGGER trg_catalog_review_metadata_locked_parameters
BEFORE UPDATE OF reviewer_label,review_reason,version_number ON parameters
WHEN OLD.status IN ('approved','suspended','obsolete') AND NEW.status=OLD.status
AND (COALESCE(NEW.reviewer_label,'')<>COALESCE(OLD.reviewer_label,'') OR COALESCE(NEW.review_reason,'')<>COALESCE(OLD.review_reason,'') OR NEW.version_number<>OLD.version_number)
BEGIN SELECT RAISE(ABORT,'approved catalog review metadata is immutable'); END;
CREATE TRIGGER trg_catalog_review_metadata_locked_units
BEFORE UPDATE OF reviewer_label,review_reason,version_number ON measurement_units
WHEN OLD.status IN ('approved','suspended','obsolete') AND NEW.status=OLD.status
AND (COALESCE(NEW.reviewer_label,'')<>COALESCE(OLD.reviewer_label,'') OR COALESCE(NEW.review_reason,'')<>COALESCE(OLD.review_reason,'') OR NEW.version_number<>OLD.version_number)
BEGIN SELECT RAISE(ABORT,'approved catalog review metadata is immutable'); END;
CREATE TRIGGER trg_catalog_review_metadata_locked_methods
BEFORE UPDATE OF reviewer_label,review_reason,version_number ON analytical_methods
WHEN OLD.status IN ('approved','suspended','obsolete') AND NEW.status=OLD.status
AND (COALESCE(NEW.reviewer_label,'')<>COALESCE(OLD.reviewer_label,'') OR COALESCE(NEW.review_reason,'')<>COALESCE(OLD.review_reason,'') OR NEW.version_number<>OLD.version_number)
BEGIN SELECT RAISE(ABORT,'approved catalog review metadata is immutable'); END;
CREATE TRIGGER trg_compatibility_review_metadata_locked
BEFORE UPDATE OF reviewer_label,review_reason,version_number ON analytical_compatibilities
WHEN OLD.status IN ('approved','suspended','obsolete') AND NEW.status=OLD.status
AND (COALESCE(NEW.reviewer_label,'')<>COALESCE(OLD.reviewer_label,'') OR COALESCE(NEW.review_reason,'')<>COALESCE(OLD.review_reason,'') OR NEW.version_number<>OLD.version_number)
BEGIN SELECT RAISE(ABORT,'approved compatibility review metadata is immutable'); END;

CREATE TRIGGER trg_compatibility_approval_dimensions
BEFORE UPDATE OF status ON analytical_compatibilities WHEN NEW.status='approved' AND OLD.status<>'approved'
AND (
 (SELECT dimension FROM parameters WHERE id=NEW.parameter_id) IS NOT NULL AND
 (SELECT dimension FROM measurement_units WHERE id=NEW.input_unit_id) IS NOT NULL AND
 (SELECT dimension FROM parameters WHERE id=NEW.parameter_id)<>(SELECT dimension FROM measurement_units WHERE id=NEW.input_unit_id)
 OR
 (NEW.normalized_unit_id IS NOT NULL AND
  (SELECT status FROM measurement_units WHERE id=NEW.normalized_unit_id)<>'approved')
 OR
 (NEW.normalized_unit_id IS NOT NULL AND
  (SELECT dimension FROM measurement_units WHERE id=NEW.input_unit_id) IS NOT NULL AND
  (SELECT dimension FROM measurement_units WHERE id=NEW.normalized_unit_id) IS NOT NULL AND
  (SELECT dimension FROM measurement_units WHERE id=NEW.input_unit_id)<>(SELECT dimension FROM measurement_units WHERE id=NEW.normalized_unit_id))
)
BEGIN SELECT RAISE(ABORT,'compatibility approval has incompatible dimensions or unapproved normalized unit'); END;

-- Estados aprovados em versões anteriores não tinham trilha completa.
-- Rebaixá-los para nova revisão evita atribuir retroativamente uma aprovação não auditada.
UPDATE matrices SET status='under_review',reviewer_label='migração schema v11',
 review_reason='Estado legado migrado; não havia trilha completa de revisão. Exige nova avaliação.'
 WHERE status IN ('approved','suspended','obsolete');
UPDATE parameters SET status='under_review',reviewer_label='migração schema v11',
 review_reason='Estado legado migrado; não havia trilha completa de revisão. Exige nova avaliação.'
 WHERE status IN ('approved','suspended','obsolete');
UPDATE measurement_units SET status='under_review',reviewer_label='migração schema v11',
 review_reason='Estado legado migrado; não havia trilha completa de revisão. Exige nova avaliação.'
 WHERE status IN ('approved','suspended','obsolete');
UPDATE analytical_methods SET status='under_review',reviewer_label='migração schema v11',
 review_reason='Estado legado migrado; não havia trilha completa de revisão. Exige nova avaliação.'
 WHERE status IN ('approved','suspended','obsolete');
UPDATE analytical_compatibilities SET status='under_review',
 reviewer_label=COALESCE(NULLIF(trim(reviewer_label),''),'migração schema v11'),
 review_reason='Estado legado migrado; não havia trilha completa de revisão. Exige nova avaliação.'
 WHERE status IN ('approved','suspended','obsolete');
"""


SCHEMA_V12 = """
-- Relação explícita de sucessão: versões anteriores permanecem imutáveis e referenciáveis.
ALTER TABLE matrices ADD COLUMN supersedes_id TEXT REFERENCES matrices(id) ON DELETE RESTRICT;
ALTER TABLE parameters ADD COLUMN supersedes_id TEXT REFERENCES parameters(id) ON DELETE RESTRICT;
ALTER TABLE measurement_units ADD COLUMN supersedes_id TEXT REFERENCES measurement_units(id) ON DELETE RESTRICT;
ALTER TABLE analytical_methods ADD COLUMN supersedes_id TEXT REFERENCES analytical_methods(id) ON DELETE RESTRICT;
ALTER TABLE analytical_compatibilities ADD COLUMN supersedes_id TEXT REFERENCES analytical_compatibilities(id) ON DELETE RESTRICT;

CREATE UNIQUE INDEX idx_matrices_one_successor ON matrices(supersedes_id) WHERE supersedes_id IS NOT NULL;
CREATE UNIQUE INDEX idx_parameters_one_successor ON parameters(supersedes_id) WHERE supersedes_id IS NOT NULL;
CREATE UNIQUE INDEX idx_units_one_successor ON measurement_units(supersedes_id) WHERE supersedes_id IS NOT NULL;
CREATE UNIQUE INDEX idx_methods_one_successor ON analytical_methods(supersedes_id) WHERE supersedes_id IS NOT NULL;
CREATE UNIQUE INDEX idx_compatibilities_one_successor ON analytical_compatibilities(supersedes_id) WHERE supersedes_id IS NOT NULL;

CREATE TRIGGER trg_matrix_successor_valid
BEFORE INSERT ON matrices WHEN NEW.supersedes_id IS NOT NULL AND NOT EXISTS(
 SELECT 1 FROM matrices p WHERE p.id=NEW.supersedes_id AND p.status='obsolete'
 AND NEW.version_number=p.version_number+1)
BEGIN SELECT RAISE(ABORT,'matrix successor must follow an obsolete prior version'); END;
CREATE TRIGGER trg_parameter_successor_valid
BEFORE INSERT ON parameters WHEN NEW.supersedes_id IS NOT NULL AND NOT EXISTS(
 SELECT 1 FROM parameters p WHERE p.id=NEW.supersedes_id AND p.status='obsolete'
 AND NEW.version_number=p.version_number+1)
BEGIN SELECT RAISE(ABORT,'parameter successor must follow an obsolete prior version'); END;
CREATE TRIGGER trg_unit_successor_valid
BEFORE INSERT ON measurement_units WHEN NEW.supersedes_id IS NOT NULL AND NOT EXISTS(
 SELECT 1 FROM measurement_units p WHERE p.id=NEW.supersedes_id AND p.status='obsolete'
 AND NEW.version_number=p.version_number+1)
BEGIN SELECT RAISE(ABORT,'unit successor must follow an obsolete prior version'); END;
CREATE TRIGGER trg_method_successor_valid
BEFORE INSERT ON analytical_methods WHEN NEW.supersedes_id IS NOT NULL AND NOT EXISTS(
 SELECT 1 FROM analytical_methods p WHERE p.id=NEW.supersedes_id AND p.status='obsolete'
 AND NEW.version_number=p.version_number+1)
BEGIN SELECT RAISE(ABORT,'method successor must follow an obsolete prior version'); END;
CREATE TRIGGER trg_compatibility_successor_valid
BEFORE INSERT ON analytical_compatibilities WHEN NEW.supersedes_id IS NOT NULL AND NOT EXISTS(
 SELECT 1 FROM analytical_compatibilities p WHERE p.id=NEW.supersedes_id AND p.status='obsolete'
 AND NEW.version_number=p.version_number+1)
BEGIN SELECT RAISE(ABORT,'compatibility successor must follow an obsolete prior version'); END;

CREATE TRIGGER trg_matrix_lineage_immutable BEFORE UPDATE OF supersedes_id,version_number ON matrices
WHEN NEW.supersedes_id IS NOT OLD.supersedes_id OR NEW.version_number<>OLD.version_number
BEGIN SELECT RAISE(ABORT,'matrix version lineage is immutable'); END;
CREATE TRIGGER trg_parameter_lineage_immutable BEFORE UPDATE OF supersedes_id,version_number ON parameters
WHEN NEW.supersedes_id IS NOT OLD.supersedes_id OR NEW.version_number<>OLD.version_number
BEGIN SELECT RAISE(ABORT,'parameter version lineage is immutable'); END;
CREATE TRIGGER trg_unit_lineage_immutable BEFORE UPDATE OF supersedes_id,version_number ON measurement_units
WHEN NEW.supersedes_id IS NOT OLD.supersedes_id OR NEW.version_number<>OLD.version_number
BEGIN SELECT RAISE(ABORT,'unit version lineage is immutable'); END;
CREATE TRIGGER trg_method_lineage_immutable BEFORE UPDATE OF supersedes_id,version_number ON analytical_methods
WHEN NEW.supersedes_id IS NOT OLD.supersedes_id OR NEW.version_number<>OLD.version_number
BEGIN SELECT RAISE(ABORT,'method version lineage is immutable'); END;
CREATE TRIGGER trg_compatibility_lineage_immutable BEFORE UPDATE OF supersedes_id,version_number ON analytical_compatibilities
WHEN NEW.supersedes_id IS NOT OLD.supersedes_id OR NEW.version_number<>OLD.version_number
BEGIN SELECT RAISE(ABORT,'compatibility version lineage is immutable'); END;
"""


SCHEMA_V13 = """
-- Histórico append-only das alterações de metadados em rascunhos do catálogo.
CREATE TABLE catalog_item_metadata_reviews(
 id TEXT PRIMARY KEY,
 entity_type TEXT NOT NULL CHECK(entity_type IN (
   'matrices','parameters','measurement_units','analytical_methods','analytical_compatibilities'
 )),
 entity_id TEXT NOT NULL,
 version_number INTEGER NOT NULL CHECK(version_number>0),
 status_at_change TEXT NOT NULL,
 reviewer_label TEXT NOT NULL CHECK(length(trim(reviewer_label))>0),
 reason TEXT NOT NULL CHECK(length(trim(reason))>0),
 before_json TEXT NOT NULL,
 after_json TEXT NOT NULL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_catalog_metadata_reviews_entity
 ON catalog_item_metadata_reviews(entity_type,entity_id,created_at);
CREATE TRIGGER trg_catalog_metadata_reviews_no_update
BEFORE UPDATE ON catalog_item_metadata_reviews
BEGIN SELECT RAISE(ABORT,'catalog metadata history is immutable'); END;
CREATE TRIGGER trg_catalog_metadata_reviews_no_delete
BEFORE DELETE ON catalog_item_metadata_reviews
BEGIN SELECT RAISE(ABORT,'catalog metadata history is immutable'); END;

CREATE TRIGGER trg_matrix_metadata_edit_guard
BEFORE UPDATE OF code,name,description ON matrices
WHEN OLD.code<>NEW.code OR OLD.name<>NEW.name OR COALESCE(OLD.description,'')<>COALESCE(NEW.description,'')
BEGIN
 SELECT CASE WHEN OLD.status<>'draft' OR NEW.status<>'draft'
   THEN RAISE(ABORT,'catalog metadata can only be edited while draft') END;
 SELECT CASE WHEN NEW.reviewer_label IS NULL OR length(trim(NEW.reviewer_label))=0
   OR NEW.review_reason IS NULL OR length(trim(NEW.review_reason))=0
   THEN RAISE(ABORT,'catalog metadata edit requires reviewer and reason') END;
END;
CREATE TRIGGER trg_matrix_metadata_edit_history
AFTER UPDATE OF code,name,description ON matrices
WHEN OLD.code<>NEW.code OR OLD.name<>NEW.name OR COALESCE(OLD.description,'')<>COALESCE(NEW.description,'')
BEGIN
 INSERT INTO catalog_item_metadata_reviews(id,entity_type,entity_id,version_number,status_at_change,reviewer_label,reason,before_json,after_json)
 VALUES(lower(hex(randomblob(16))),'matrices',NEW.id,NEW.version_number,NEW.status,NEW.reviewer_label,NEW.review_reason,
 json_object('code',OLD.code,'name',OLD.name,'description',OLD.description),
 json_object('code',NEW.code,'name',NEW.name,'description',NEW.description));
END;

CREATE TRIGGER trg_parameter_metadata_edit_guard
BEFORE UPDATE OF code,preferred_name,dimension,description ON parameters
WHEN OLD.code<>NEW.code OR OLD.preferred_name<>NEW.preferred_name OR COALESCE(OLD.dimension,'')<>COALESCE(NEW.dimension,'') OR COALESCE(OLD.description,'')<>COALESCE(NEW.description,'')
BEGIN
 SELECT CASE WHEN OLD.status<>'draft' OR NEW.status<>'draft'
   THEN RAISE(ABORT,'catalog metadata can only be edited while draft') END;
 SELECT CASE WHEN NEW.reviewer_label IS NULL OR length(trim(NEW.reviewer_label))=0
   OR NEW.review_reason IS NULL OR length(trim(NEW.review_reason))=0
   THEN RAISE(ABORT,'catalog metadata edit requires reviewer and reason') END;
END;
CREATE TRIGGER trg_parameter_metadata_edit_history
AFTER UPDATE OF code,preferred_name,dimension,description ON parameters
WHEN OLD.code<>NEW.code OR OLD.preferred_name<>NEW.preferred_name OR COALESCE(OLD.dimension,'')<>COALESCE(NEW.dimension,'') OR COALESCE(OLD.description,'')<>COALESCE(NEW.description,'')
BEGIN
 INSERT INTO catalog_item_metadata_reviews(id,entity_type,entity_id,version_number,status_at_change,reviewer_label,reason,before_json,after_json)
 VALUES(lower(hex(randomblob(16))),'parameters',NEW.id,NEW.version_number,NEW.status,NEW.reviewer_label,NEW.review_reason,
 json_object('code',OLD.code,'preferred_name',OLD.preferred_name,'dimension',OLD.dimension,'description',OLD.description),
 json_object('code',NEW.code,'preferred_name',NEW.preferred_name,'dimension',NEW.dimension,'description',NEW.description));
END;

CREATE TRIGGER trg_unit_metadata_edit_guard
BEFORE UPDATE OF code,symbol,name,dimension,definition ON measurement_units
WHEN OLD.code<>NEW.code OR OLD.symbol<>NEW.symbol OR OLD.name<>NEW.name OR COALESCE(OLD.dimension,'')<>COALESCE(NEW.dimension,'') OR COALESCE(OLD.definition,'')<>COALESCE(NEW.definition,'')
BEGIN
 SELECT CASE WHEN OLD.status<>'draft' OR NEW.status<>'draft'
   THEN RAISE(ABORT,'catalog metadata can only be edited while draft') END;
 SELECT CASE WHEN NEW.reviewer_label IS NULL OR length(trim(NEW.reviewer_label))=0
   OR NEW.review_reason IS NULL OR length(trim(NEW.review_reason))=0
   THEN RAISE(ABORT,'catalog metadata edit requires reviewer and reason') END;
END;
CREATE TRIGGER trg_unit_metadata_edit_history
AFTER UPDATE OF code,symbol,name,dimension,definition ON measurement_units
WHEN OLD.code<>NEW.code OR OLD.symbol<>NEW.symbol OR OLD.name<>NEW.name OR COALESCE(OLD.dimension,'')<>COALESCE(NEW.dimension,'') OR COALESCE(OLD.definition,'')<>COALESCE(NEW.definition,'')
BEGIN
 INSERT INTO catalog_item_metadata_reviews(id,entity_type,entity_id,version_number,status_at_change,reviewer_label,reason,before_json,after_json)
 VALUES(lower(hex(randomblob(16))),'measurement_units',NEW.id,NEW.version_number,NEW.status,NEW.reviewer_label,NEW.review_reason,
 json_object('code',OLD.code,'symbol',OLD.symbol,'name',OLD.name,'dimension',OLD.dimension,'definition',OLD.definition),
 json_object('code',NEW.code,'symbol',NEW.symbol,'name',NEW.name,'dimension',NEW.dimension,'definition',NEW.definition));
END;

CREATE TRIGGER trg_method_metadata_edit_guard
BEFORE UPDATE OF code,name,description,source_id,version_label,limitations ON analytical_methods
WHEN OLD.code<>NEW.code OR OLD.name<>NEW.name OR COALESCE(OLD.description,'')<>COALESCE(NEW.description,'') OR OLD.source_id IS NOT NEW.source_id OR COALESCE(OLD.version_label,'')<>COALESCE(NEW.version_label,'') OR COALESCE(OLD.limitations,'')<>COALESCE(NEW.limitations,'')
BEGIN
 SELECT CASE WHEN OLD.status<>'draft' OR NEW.status<>'draft'
   THEN RAISE(ABORT,'catalog metadata can only be edited while draft') END;
 SELECT CASE WHEN NEW.reviewer_label IS NULL OR length(trim(NEW.reviewer_label))=0
   OR NEW.review_reason IS NULL OR length(trim(NEW.review_reason))=0
   THEN RAISE(ABORT,'catalog metadata edit requires reviewer and reason') END;
END;
CREATE TRIGGER trg_method_metadata_edit_history
AFTER UPDATE OF code,name,description,source_id,version_label,limitations ON analytical_methods
WHEN OLD.code<>NEW.code OR OLD.name<>NEW.name OR COALESCE(OLD.description,'')<>COALESCE(NEW.description,'') OR OLD.source_id IS NOT NEW.source_id OR COALESCE(OLD.version_label,'')<>COALESCE(NEW.version_label,'') OR COALESCE(OLD.limitations,'')<>COALESCE(NEW.limitations,'')
BEGIN
 INSERT INTO catalog_item_metadata_reviews(id,entity_type,entity_id,version_number,status_at_change,reviewer_label,reason,before_json,after_json)
 VALUES(lower(hex(randomblob(16))),'analytical_methods',NEW.id,NEW.version_number,NEW.status,NEW.reviewer_label,NEW.review_reason,
 json_object('code',OLD.code,'name',OLD.name,'description',OLD.description,'source_id',OLD.source_id,'version_label',OLD.version_label,'limitations',OLD.limitations),
 json_object('code',NEW.code,'name',NEW.name,'description',NEW.description,'source_id',NEW.source_id,'version_label',NEW.version_label,'limitations',NEW.limitations));
END;

CREATE TRIGGER trg_compatibility_metadata_edit_guard
BEFORE UPDATE OF matrix_id,parameter_id,method_id,input_unit_id,normalized_unit_id,source_id,conditions,limitations,valid_from,valid_until ON analytical_compatibilities
WHEN OLD.matrix_id<>NEW.matrix_id OR OLD.parameter_id<>NEW.parameter_id OR OLD.method_id<>NEW.method_id OR OLD.input_unit_id<>NEW.input_unit_id OR OLD.normalized_unit_id IS NOT NEW.normalized_unit_id OR OLD.source_id IS NOT NEW.source_id OR COALESCE(OLD.conditions,'')<>COALESCE(NEW.conditions,'') OR COALESCE(OLD.limitations,'')<>COALESCE(NEW.limitations,'') OR COALESCE(OLD.valid_from,'')<>COALESCE(NEW.valid_from,'') OR COALESCE(OLD.valid_until,'')<>COALESCE(NEW.valid_until,'')
BEGIN
 SELECT CASE WHEN OLD.status<>'draft' OR NEW.status<>'draft'
   THEN RAISE(ABORT,'compatibility metadata can only be edited while draft') END;
 SELECT CASE WHEN NEW.reviewer_label IS NULL OR length(trim(NEW.reviewer_label))=0
   OR NEW.review_reason IS NULL OR length(trim(NEW.review_reason))=0
   THEN RAISE(ABORT,'catalog metadata edit requires reviewer and reason') END;
END;
CREATE TRIGGER trg_compatibility_metadata_edit_history
AFTER UPDATE OF matrix_id,parameter_id,method_id,input_unit_id,normalized_unit_id,source_id,conditions,limitations,valid_from,valid_until ON analytical_compatibilities
WHEN OLD.matrix_id<>NEW.matrix_id OR OLD.parameter_id<>NEW.parameter_id OR OLD.method_id<>NEW.method_id OR OLD.input_unit_id<>NEW.input_unit_id OR OLD.normalized_unit_id IS NOT NEW.normalized_unit_id OR OLD.source_id IS NOT NEW.source_id OR COALESCE(OLD.conditions,'')<>COALESCE(NEW.conditions,'') OR COALESCE(OLD.limitations,'')<>COALESCE(NEW.limitations,'') OR COALESCE(OLD.valid_from,'')<>COALESCE(NEW.valid_from,'') OR COALESCE(OLD.valid_until,'')<>COALESCE(NEW.valid_until,'')
BEGIN
 INSERT INTO catalog_item_metadata_reviews(id,entity_type,entity_id,version_number,status_at_change,reviewer_label,reason,before_json,after_json)
 VALUES(lower(hex(randomblob(16))),'analytical_compatibilities',NEW.id,NEW.version_number,NEW.status,NEW.reviewer_label,NEW.review_reason,
 json_object('matrix_id',OLD.matrix_id,'parameter_id',OLD.parameter_id,'method_id',OLD.method_id,'input_unit_id',OLD.input_unit_id,'normalized_unit_id',OLD.normalized_unit_id,'source_id',OLD.source_id,'conditions',OLD.conditions,'limitations',OLD.limitations,'valid_from',OLD.valid_from,'valid_until',OLD.valid_until),
 json_object('matrix_id',NEW.matrix_id,'parameter_id',NEW.parameter_id,'method_id',NEW.method_id,'input_unit_id',NEW.input_unit_id,'normalized_unit_id',NEW.normalized_unit_id,'source_id',NEW.source_id,'conditions',NEW.conditions,'limitations',NEW.limitations,'valid_from',NEW.valid_from,'valid_until',NEW.valid_until));
END;

-- Consome o contexto de autoria após cada edição: a próxima alteração deve declarar nova justificativa.
CREATE TRIGGER trg_matrix_metadata_clear_context
AFTER UPDATE OF code,name,description ON matrices
WHEN OLD.code<>NEW.code OR OLD.name<>NEW.name OR COALESCE(OLD.description,'')<>COALESCE(NEW.description,'')
BEGIN UPDATE matrices SET reviewer_label=NULL,review_reason=NULL WHERE id=NEW.id; END;
CREATE TRIGGER trg_parameter_metadata_clear_context
AFTER UPDATE OF code,preferred_name,dimension,description ON parameters
WHEN OLD.code<>NEW.code OR OLD.preferred_name<>NEW.preferred_name OR COALESCE(OLD.dimension,'')<>COALESCE(NEW.dimension,'') OR COALESCE(OLD.description,'')<>COALESCE(NEW.description,'')
BEGIN UPDATE parameters SET reviewer_label=NULL,review_reason=NULL WHERE id=NEW.id; END;
CREATE TRIGGER trg_unit_metadata_clear_context
AFTER UPDATE OF code,symbol,name,dimension,definition ON measurement_units
WHEN OLD.code<>NEW.code OR OLD.symbol<>NEW.symbol OR OLD.name<>NEW.name OR COALESCE(OLD.dimension,'')<>COALESCE(NEW.dimension,'') OR COALESCE(OLD.definition,'')<>COALESCE(NEW.definition,'')
BEGIN UPDATE measurement_units SET reviewer_label=NULL,review_reason=NULL WHERE id=NEW.id; END;
CREATE TRIGGER trg_method_metadata_clear_context
AFTER UPDATE OF code,name,description,source_id,version_label,limitations ON analytical_methods
WHEN OLD.code<>NEW.code OR OLD.name<>NEW.name OR COALESCE(OLD.description,'')<>COALESCE(NEW.description,'') OR OLD.source_id IS NOT NEW.source_id OR COALESCE(OLD.version_label,'')<>COALESCE(NEW.version_label,'') OR COALESCE(OLD.limitations,'')<>COALESCE(NEW.limitations,'')
BEGIN UPDATE analytical_methods SET reviewer_label=NULL,review_reason=NULL WHERE id=NEW.id; END;
CREATE TRIGGER trg_compatibility_metadata_clear_context
AFTER UPDATE OF matrix_id,parameter_id,method_id,input_unit_id,normalized_unit_id,source_id,conditions,limitations,valid_from,valid_until ON analytical_compatibilities
WHEN OLD.matrix_id<>NEW.matrix_id OR OLD.parameter_id<>NEW.parameter_id OR OLD.method_id<>NEW.method_id OR OLD.input_unit_id<>NEW.input_unit_id OR OLD.normalized_unit_id IS NOT NEW.normalized_unit_id OR OLD.source_id IS NOT NEW.source_id OR COALESCE(OLD.conditions,'')<>COALESCE(NEW.conditions,'') OR COALESCE(OLD.limitations,'')<>COALESCE(NEW.limitations,'') OR COALESCE(OLD.valid_from,'')<>COALESCE(NEW.valid_from,'') OR COALESCE(OLD.valid_until,'')<>COALESCE(NEW.valid_until,'')
BEGIN UPDATE analytical_compatibilities SET reviewer_label=NULL,review_reason=NULL WHERE id=NEW.id; END;

-- Novas raízes começam em v1; versões superiores precisam declarar sucessão explícita.
CREATE TRIGGER trg_matrix_root_version_valid
BEFORE INSERT ON matrices WHEN NEW.supersedes_id IS NULL AND NEW.version_number<>1
BEGIN SELECT RAISE(ABORT,'new matrix roots must start at version 1'); END;
CREATE TRIGGER trg_parameter_root_version_valid
BEFORE INSERT ON parameters WHEN NEW.supersedes_id IS NULL AND NEW.version_number<>1
BEGIN SELECT RAISE(ABORT,'new parameter roots must start at version 1'); END;
CREATE TRIGGER trg_unit_root_version_valid
BEFORE INSERT ON measurement_units WHEN NEW.supersedes_id IS NULL AND NEW.version_number<>1
BEGIN SELECT RAISE(ABORT,'new unit roots must start at version 1'); END;
CREATE TRIGGER trg_method_root_version_valid
BEFORE INSERT ON analytical_methods WHEN NEW.supersedes_id IS NULL AND NEW.version_number<>1
BEGIN SELECT RAISE(ABORT,'new method roots must start at version 1'); END;
CREATE TRIGGER trg_compatibility_root_version_valid
BEFORE INSERT ON analytical_compatibilities WHEN NEW.supersedes_id IS NULL AND NEW.version_number<>1
BEGIN SELECT RAISE(ABORT,'new compatibility roots must start at version 1'); END;

-- Um item já aprovado/suspenso/obsoleto não pode voltar a rascunho para contornar o versionamento.
CREATE TRIGGER trg_matrix_no_reopen_as_draft
BEFORE UPDATE OF status ON matrices
WHEN OLD.status IN ('approved','suspended','obsolete') AND NEW.status='draft'
BEGIN SELECT RAISE(ABORT,'reviewed catalog items cannot be reopened as draft'); END;
CREATE TRIGGER trg_parameter_no_reopen_as_draft
BEFORE UPDATE OF status ON parameters
WHEN OLD.status IN ('approved','suspended','obsolete') AND NEW.status='draft'
BEGIN SELECT RAISE(ABORT,'reviewed catalog items cannot be reopened as draft'); END;
CREATE TRIGGER trg_unit_no_reopen_as_draft
BEFORE UPDATE OF status ON measurement_units
WHEN OLD.status IN ('approved','suspended','obsolete') AND NEW.status='draft'
BEGIN SELECT RAISE(ABORT,'reviewed catalog items cannot be reopened as draft'); END;
CREATE TRIGGER trg_method_no_reopen_as_draft
BEFORE UPDATE OF status ON analytical_methods
WHEN OLD.status IN ('approved','suspended','obsolete') AND NEW.status='draft'
BEGIN SELECT RAISE(ABORT,'reviewed catalog items cannot be reopened as draft'); END;
CREATE TRIGGER trg_compatibility_no_reopen_as_draft
BEFORE UPDATE OF status ON analytical_compatibilities
WHEN OLD.status IN ('approved','suspended','obsolete') AND NEW.status='draft'
BEGIN SELECT RAISE(ABORT,'reviewed compatibilities cannot be reopened as draft'); END;

-- Obsolescência é terminal; reativação exige sucessora, nunca reaproveitamento do mesmo ID.
CREATE TRIGGER trg_matrix_obsolete_terminal
BEFORE UPDATE OF status ON matrices
WHEN OLD.status='obsolete' AND NEW.status<>'obsolete'
BEGIN SELECT RAISE(ABORT,'obsolete catalog versions are terminal'); END;
CREATE TRIGGER trg_parameter_obsolete_terminal
BEFORE UPDATE OF status ON parameters
WHEN OLD.status='obsolete' AND NEW.status<>'obsolete'
BEGIN SELECT RAISE(ABORT,'obsolete catalog versions are terminal'); END;
CREATE TRIGGER trg_unit_obsolete_terminal
BEFORE UPDATE OF status ON measurement_units
WHEN OLD.status='obsolete' AND NEW.status<>'obsolete'
BEGIN SELECT RAISE(ABORT,'obsolete catalog versions are terminal'); END;
CREATE TRIGGER trg_method_obsolete_terminal
BEFORE UPDATE OF status ON analytical_methods
WHEN OLD.status='obsolete' AND NEW.status<>'obsolete'
BEGIN SELECT RAISE(ABORT,'obsolete catalog versions are terminal'); END;
CREATE TRIGGER trg_compatibility_obsolete_terminal
BEFORE UPDATE OF status ON analytical_compatibilities
WHEN OLD.status='obsolete' AND NEW.status<>'obsolete'
BEGIN SELECT RAISE(ABORT,'obsolete compatibility versions are terminal'); END;

-- Impede que evidências ou itens sejam invalidados enquanto compatibilidades/regras dependentes seguem aprovadas.
CREATE TRIGGER trg_matrix_status_preserves_approved_compatibilities
BEFORE UPDATE OF status ON matrices
WHEN OLD.status='approved' AND NEW.status<>'approved' AND EXISTS(
 SELECT 1 FROM analytical_compatibilities ac WHERE ac.matrix_id=OLD.id AND ac.status='approved'
)
BEGIN SELECT RAISE(ABORT,'suspend approved compatibilities before changing matrix status'); END;
CREATE TRIGGER trg_parameter_status_preserves_approved_compatibilities
BEFORE UPDATE OF status ON parameters
WHEN OLD.status='approved' AND NEW.status<>'approved' AND EXISTS(
 SELECT 1 FROM analytical_compatibilities ac WHERE ac.parameter_id=OLD.id AND ac.status='approved'
)
BEGIN SELECT RAISE(ABORT,'suspend approved compatibilities before changing parameter status'); END;
CREATE TRIGGER trg_method_status_preserves_approved_compatibilities
BEFORE UPDATE OF status ON analytical_methods
WHEN OLD.status='approved' AND NEW.status<>'approved' AND EXISTS(
 SELECT 1 FROM analytical_compatibilities ac WHERE ac.method_id=OLD.id AND ac.status='approved'
)
BEGIN SELECT RAISE(ABORT,'suspend approved compatibilities before changing method status'); END;
CREATE TRIGGER trg_unit_status_preserves_approved_dependencies
BEFORE UPDATE OF status ON measurement_units
WHEN OLD.status='approved' AND NEW.status<>'approved' AND (
 EXISTS(SELECT 1 FROM analytical_compatibilities ac
        WHERE ac.status='approved' AND (ac.input_unit_id=OLD.id OR ac.normalized_unit_id=OLD.id))
 OR EXISTS(SELECT 1 FROM unit_conversion_rules cr
           WHERE cr.status='approved' AND (cr.source_unit_id=OLD.id OR cr.target_unit_id=OLD.id))
)
BEGIN SELECT RAISE(ABORT,'suspend approved analytical dependencies before changing unit status'); END;
CREATE TRIGGER trg_source_status_preserves_approved_dependencies
BEFORE UPDATE OF verification_status ON technical_sources
WHEN OLD.verification_status='verified' AND NEW.verification_status<>'verified' AND (
 EXISTS(SELECT 1 FROM analytical_methods am WHERE am.source_id=OLD.id AND am.status='approved')
 OR EXISTS(SELECT 1 FROM analytical_compatibilities ac
           LEFT JOIN analytical_methods am ON am.id=ac.method_id
           WHERE ac.status='approved' AND COALESCE(ac.source_id,am.source_id)=OLD.id)
 OR EXISTS(SELECT 1 FROM unit_conversion_rules cr WHERE cr.source_id=OLD.id AND cr.status='approved')
)
BEGIN SELECT RAISE(ABORT,'suspend approved technical dependencies before changing source verification'); END;

-- Revisão de fontes técnicas também é aplicada no banco, não apenas no serviço.
ALTER TABLE technical_sources ADD COLUMN reviewer_label TEXT;
ALTER TABLE technical_sources ADD COLUMN review_reason TEXT;
ALTER TABLE technical_source_reviews ADD COLUMN snapshot_json TEXT NOT NULL DEFAULT '{}';

CREATE TRIGGER trg_source_status_requires_review_context
BEFORE UPDATE OF verification_status ON technical_sources
WHEN OLD.verification_status<>NEW.verification_status AND (
 NEW.reviewer_label IS NULL OR length(trim(NEW.reviewer_label))=0
 OR NEW.review_reason IS NULL OR length(trim(NEW.review_reason))=0
)
BEGIN SELECT RAISE(ABORT,'source verification change requires reviewer and reason'); END;

CREATE TRIGGER trg_source_status_review_history
AFTER UPDATE OF verification_status ON technical_sources
WHEN OLD.verification_status<>NEW.verification_status
BEGIN
 INSERT INTO technical_source_reviews(
  id,source_id,verification_status,reviewer_label,reason,snapshot_json
 )
 VALUES(
  lower(hex(randomblob(16))),NEW.id,NEW.verification_status,NEW.reviewer_label,NEW.review_reason,
  json_object('title',NEW.title,'institution',NEW.institution,'authors',NEW.authors,
   'edition',NEW.edition,'publication_year',NEW.publication_year,'identifier',NEW.identifier,
   'url',NEW.url,'locator',NEW.locator,'accessed_at',NEW.accessed_at,'notes',NEW.notes)
 );
END;
CREATE TRIGGER trg_source_status_clear_review_context
AFTER UPDATE OF verification_status ON technical_sources
WHEN OLD.verification_status<>NEW.verification_status
BEGIN UPDATE technical_sources SET reviewer_label=NULL,review_reason=NULL WHERE id=NEW.id; END;

CREATE TRIGGER trg_source_metadata_locked_after_review
BEFORE UPDATE OF title,institution,authors,edition,publication_year,identifier,url,locator,accessed_at,notes
ON technical_sources
WHEN OLD.title<>NEW.title OR COALESCE(OLD.institution,'')<>COALESCE(NEW.institution,'')
 OR COALESCE(OLD.authors,'')<>COALESCE(NEW.authors,'')
 OR COALESCE(OLD.edition,'')<>COALESCE(NEW.edition,'')
 OR OLD.publication_year IS NOT NEW.publication_year
 OR COALESCE(OLD.identifier,'')<>COALESCE(NEW.identifier,'')
 OR COALESCE(OLD.url,'')<>COALESCE(NEW.url,'')
 OR COALESCE(OLD.locator,'')<>COALESCE(NEW.locator,'')
 OR COALESCE(OLD.accessed_at,'')<>COALESCE(NEW.accessed_at,'')
 OR COALESCE(OLD.notes,'')<>COALESCE(NEW.notes,'')
BEGIN
 SELECT CASE WHEN OLD.verification_status<>'unverified' OR NEW.verification_status<>'unverified'
  THEN RAISE(ABORT,'source metadata is immutable after review begins; create a new source record') END;
END;

CREATE TRIGGER trg_source_review_cannot_return_to_unverified
BEFORE UPDATE OF verification_status ON technical_sources
WHEN OLD.verification_status<>'unverified' AND NEW.verification_status='unverified'
BEGIN SELECT RAISE(ABORT,'reviewed technical sources cannot return to unverified'); END;

-- Contexto de autoria não pode ser alterado isoladamente depois do evento registrado.
CREATE TRIGGER trg_matrix_review_context_guard
BEFORE UPDATE OF reviewer_label,review_reason ON matrices
WHEN OLD.status=NEW.status
 AND NOT (NEW.reviewer_label IS NULL AND NEW.review_reason IS NULL)
 AND NOT (OLD.code<>NEW.code OR OLD.name<>NEW.name OR COALESCE(OLD.description,'')<>COALESCE(NEW.description,''))
BEGIN SELECT RAISE(ABORT,'review context can only accompany a status or metadata event'); END;
CREATE TRIGGER trg_parameter_review_context_guard
BEFORE UPDATE OF reviewer_label,review_reason ON parameters
WHEN OLD.status=NEW.status
 AND NOT (NEW.reviewer_label IS NULL AND NEW.review_reason IS NULL)
 AND NOT (OLD.code<>NEW.code OR OLD.preferred_name<>NEW.preferred_name OR COALESCE(OLD.dimension,'')<>COALESCE(NEW.dimension,'') OR COALESCE(OLD.description,'')<>COALESCE(NEW.description,''))
BEGIN SELECT RAISE(ABORT,'review context can only accompany a status or metadata event'); END;
CREATE TRIGGER trg_unit_review_context_guard
BEFORE UPDATE OF reviewer_label,review_reason ON measurement_units
WHEN OLD.status=NEW.status
 AND NOT (NEW.reviewer_label IS NULL AND NEW.review_reason IS NULL)
 AND NOT (OLD.code<>NEW.code OR OLD.symbol<>NEW.symbol OR OLD.name<>NEW.name OR COALESCE(OLD.dimension,'')<>COALESCE(NEW.dimension,'') OR COALESCE(OLD.definition,'')<>COALESCE(NEW.definition,''))
BEGIN SELECT RAISE(ABORT,'review context can only accompany a status or metadata event'); END;
CREATE TRIGGER trg_method_review_context_guard
BEFORE UPDATE OF reviewer_label,review_reason ON analytical_methods
WHEN OLD.status=NEW.status
 AND NOT (NEW.reviewer_label IS NULL AND NEW.review_reason IS NULL)
 AND NOT (OLD.code<>NEW.code OR OLD.name<>NEW.name OR COALESCE(OLD.description,'')<>COALESCE(NEW.description,'') OR OLD.source_id IS NOT NEW.source_id OR COALESCE(OLD.version_label,'')<>COALESCE(NEW.version_label,'') OR COALESCE(OLD.limitations,'')<>COALESCE(NEW.limitations,''))
BEGIN SELECT RAISE(ABORT,'review context can only accompany a status or metadata event'); END;
CREATE TRIGGER trg_compatibility_review_context_guard
BEFORE UPDATE OF reviewer_label,review_reason ON analytical_compatibilities
WHEN OLD.status=NEW.status
 AND NOT (NEW.reviewer_label IS NULL AND NEW.review_reason IS NULL)
 AND NOT (OLD.matrix_id<>NEW.matrix_id OR OLD.parameter_id<>NEW.parameter_id OR OLD.method_id<>NEW.method_id OR OLD.input_unit_id<>NEW.input_unit_id OR OLD.normalized_unit_id IS NOT NEW.normalized_unit_id OR OLD.source_id IS NOT NEW.source_id OR COALESCE(OLD.conditions,'')<>COALESCE(NEW.conditions,'') OR COALESCE(OLD.limitations,'')<>COALESCE(NEW.limitations,'') OR COALESCE(OLD.valid_from,'')<>COALESCE(NEW.valid_from,'') OR COALESCE(OLD.valid_until,'')<>COALESCE(NEW.valid_until,''))
BEGIN SELECT RAISE(ABORT,'review context can only accompany a status or metadata event'); END;
CREATE TRIGGER trg_source_review_context_guard
BEFORE UPDATE OF reviewer_label,review_reason ON technical_sources
WHEN OLD.verification_status=NEW.verification_status
 AND NOT (NEW.reviewer_label IS NULL AND NEW.review_reason IS NULL)
BEGIN SELECT RAISE(ABORT,'source review context can only accompany a verification event'); END;

-- Limpa o contexto atual após gravar o evento de mudança de estado.
"""


SCHEMA_V14 = """
-- Contas locais e eventos de segurança. Não habilita acesso remoto nem multi-organização.
CREATE TABLE users(
 id TEXT PRIMARY KEY,
 username TEXT NOT NULL COLLATE NOCASE UNIQUE CHECK(length(trim(username)) BETWEEN 3 AND 40),
 display_name TEXT NOT NULL CHECK(length(trim(display_name)) BETWEEN 1 AND 100),
 password_hash TEXT NOT NULL,
 role TEXT NOT NULL CHECK(role IN ('administrator','responsible_technician','consultant','field_assistant','data_entry')),
 status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','disabled')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 last_login_at TEXT
);
CREATE INDEX idx_users_status_role ON users(status,role);
CREATE UNIQUE INDEX idx_single_active_admin ON users(role)
 WHERE role='administrator' AND status='active';
CREATE TABLE auth_events(
 id TEXT PRIMARY KEY,
 user_id TEXT REFERENCES users(id) ON DELETE RESTRICT,
 username_key TEXT NOT NULL,
 event_type TEXT NOT NULL CHECK(event_type IN (
  'first_admin_created','user_created','user_disabled','user_enabled',
  'login_success','login_failed','logout','password_changed'
 )),
 details TEXT,
 occurred_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_auth_events_login_attempts ON auth_events(username_key,event_type,occurred_at);
CREATE INDEX idx_auth_events_user ON auth_events(user_id,occurred_at);
CREATE TRIGGER trg_auth_events_no_update
BEFORE UPDATE ON auth_events
BEGIN SELECT RAISE(ABORT,'authentication history is immutable'); END;
CREATE TRIGGER trg_auth_events_no_delete
BEFORE DELETE ON auth_events
BEGIN SELECT RAISE(ABORT,'authentication history is immutable'); END;
CREATE TRIGGER trg_users_last_admin_guard
BEFORE UPDATE OF status,role ON users
WHEN OLD.status='active' AND OLD.role='administrator'
 AND (NEW.status<>'active' OR NEW.role<>'administrator')
 AND (SELECT COUNT(*) FROM users WHERE status='active' AND role='administrator')<=1
BEGIN SELECT RAISE(ABORT,'cannot disable or demote the last active administrator'); END;
"""


SCHEMA_V15 = """
-- Contas criadas pelo administrador devem trocar a senha inicial antes de usar o sistema.
ALTER TABLE users ADD COLUMN must_change_password INTEGER NOT NULL DEFAULT 0
 CHECK(must_change_password IN (0,1));
UPDATE users SET must_change_password=1 WHERE role<>'administrator';
"""


SCHEMA_V16 = """
-- Vincula eventos operacionais à conta autenticada, preservando histórico legado sem inferir autoria.
ALTER TABLE audit_events ADD COLUMN actor_user_id TEXT REFERENCES users(id) ON DELETE RESTRICT;
CREATE INDEX idx_audit_events_actor ON audit_events(actor_user_id,occurred_at);
CREATE TRIGGER trg_audit_events_actor_active
BEFORE INSERT ON audit_events
WHEN NEW.actor_user_id IS NOT NULL
 AND NOT EXISTS(SELECT 1 FROM users WHERE id=NEW.actor_user_id AND status='active')
BEGIN SELECT RAISE(ABORT,'audit event actor must be an active user'); END;
CREATE TRIGGER trg_audit_events_no_update
BEFORE UPDATE ON audit_events
BEGIN SELECT RAISE(ABORT,'audit event history is immutable'); END;
CREATE TRIGGER trg_audit_events_no_delete
BEFORE DELETE ON audit_events
BEGIN SELECT RAISE(ABORT,'audit event history is immutable'); END;
"""
