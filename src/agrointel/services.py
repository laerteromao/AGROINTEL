"""Serviços e validações centrais do MVP."""
from uuid import uuid4
import json
from decimal import Decimal, InvalidOperation
import re
from .database import transaction

def new_id(): return str(uuid4())

def ensure_default_organization():
    with transaction() as db:
        row=db.execute("SELECT id FROM organizations ORDER BY created_at LIMIT 1").fetchone()
        if row: return row["id"]
        oid=new_id(); db.execute("INSERT INTO organizations(id,name) VALUES(?,?)",(oid,"Organização local")); return oid

def create_property(org_id,name,municipality="",state="MT",area_ha=None):
    name=name.strip()
    if not name: raise ValueError("Informe o nome da propriedade.")
    if area_ha is not None and area_ha<=0: raise ValueError("A área deve ser maior que zero.")
    rid=new_id()
    with transaction() as db:
        db.execute("INSERT INTO properties(id,organization_id,name,municipality,state,total_area_ha) VALUES(?,?,?,?,?,?)",(rid,org_id,name,municipality.strip() or None,state.strip() or None,area_ha))
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,actor_user_id) VALUES(?,?,?,?,?,current_actor_id())",(new_id(),org_id,"property",rid,"created"))
    return rid

def create_field(org_id,property_id,code,name="",area_ha=None,previous_crop="",cultivation_system=""):
    code=code.strip()
    if not code: raise ValueError("Informe o código do talhão.")
    if area_ha is not None and area_ha<=0: raise ValueError("A área deve ser maior que zero.")
    rid=new_id()
    with transaction() as db:
        if not db.execute("SELECT 1 FROM properties WHERE id=? AND organization_id=? AND status='active'",(property_id,org_id)).fetchone(): raise ValueError("Propriedade inválida para a organização ativa.")
        db.execute("INSERT INTO fields(id,organization_id,property_id,code,name,area_ha,previous_crop,cultivation_system) VALUES(?,?,?,?,?,?,?,?)",(rid,org_id,property_id,code,name.strip() or None,area_ha,previous_crop.strip() or None,cultivation_system.strip() or None))
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,actor_user_id) VALUES(?,?,?,?,?,current_actor_id())",(new_id(),org_id,"field",rid,"created"))
    return rid

def create_sample(org_id,sample_code,collected_at=None,depth_top_cm=None,depth_bottom_cm=None,field_ids=None,purpose="",notes=""):
    code=sample_code.strip()
    if not code: raise ValueError("Informe a identificação da amostra.")
    if (depth_top_cm is None) != (depth_bottom_cm is None): raise ValueError("Informe as duas profundidades ou deixe ambas sem informação.")
    if depth_top_cm is not None and depth_bottom_cm is not None and depth_bottom_cm<=depth_top_cm: raise ValueError("A profundidade final deve ser maior que a inicial.")
    field_ids = list(field_ids or [])
    if len(field_ids) != len(set(field_ids)): raise ValueError("O mesmo talhão foi informado mais de uma vez.")
    rid=new_id()
    with transaction() as db:
        db.execute("INSERT INTO samples(id,organization_id,sample_code,collected_at,depth_top_cm,depth_bottom_cm,purpose,notes) VALUES(?,?,?,?,?,?,?,?)",(rid,org_id,code,collected_at,depth_top_cm,depth_bottom_cm,purpose or None,notes or None))
        for fid in field_ids or []:
            if not db.execute("SELECT 1 FROM fields WHERE id=? AND organization_id=? AND status='active'",(fid,org_id)).fetchone(): raise ValueError("Talhão inválido para a organização ativa.")
            db.execute("INSERT INTO sample_territory_links(id,sample_id,field_id) VALUES(?,?,?)",(new_id(),rid,fid))
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,actor_user_id) VALUES(?,?,?,?,?,current_actor_id())",(new_id(),org_id,"sample",rid,"created"))
    return rid

def list_properties(org_id):
    with transaction() as db: return db.execute("SELECT * FROM properties WHERE organization_id=? ORDER BY name",(org_id,)).fetchall()
def list_fields(org_id):
    with transaction() as db: return db.execute("SELECT f.*,p.name AS property_name FROM fields f JOIN properties p ON p.id=f.property_id WHERE f.organization_id=? ORDER BY p.name,f.code",(org_id,)).fetchall()
def list_samples(org_id):
    with transaction() as db: return db.execute("SELECT s.*,GROUP_CONCAT(f.code,', ') AS field_codes FROM samples s LEFT JOIN sample_territory_links l ON l.sample_id=s.id LEFT JOIN fields f ON f.id=l.field_id WHERE s.organization_id=? GROUP BY s.id ORDER BY s.created_at DESC",(org_id,)).fetchall()
def active_properties(org_id):
    with transaction() as db: return db.execute("SELECT id,name FROM properties WHERE organization_id=? AND status='active' ORDER BY name",(org_id,)).fetchall()
def active_fields(org_id):
    with transaction() as db: return db.execute("SELECT id,code,name FROM fields WHERE organization_id=? AND status='active' ORDER BY code",(org_id,)).fetchall()


# Fluxo laboratorial manual. Os valores são preservados literalmente.
def create_laboratory(org_id, name):
    name=(name or "").strip()
    if not name: raise ValueError("Informe o nome do laboratório.")
    rid=new_id()
    with transaction() as db:
        db.execute("INSERT INTO laboratories(id,organization_id,name) VALUES(?,?,?)",(rid,org_id,name))
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,actor_user_id) VALUES(?,?,?,?,?,current_actor_id())",(new_id(),org_id,"laboratory",rid,"created"))
    return rid

def create_report(org_id, report_code, laboratory_id=None, issued_at=None, document_filename=None, document_sha256=None, document_mime_type=None, notes=""):
    code=(report_code or "").strip()
    if not code: raise ValueError("Informe a identificação do laudo.")
    if document_sha256 and (len(document_sha256)!=64 or any(c not in "0123456789abcdefABCDEF" for c in document_sha256)):
        raise ValueError("O SHA-256 deve conter exatamente 64 caracteres hexadecimais.")
    rid=new_id()
    with transaction() as db:
        if laboratory_id and not db.execute("SELECT 1 FROM laboratories WHERE id=? AND organization_id=? AND status='active'",(laboratory_id,org_id)).fetchone():
            raise ValueError("Laboratório inválido para a organização ativa.")
        db.execute("""INSERT INTO reports(id,organization_id,laboratory_id,report_code,issued_at,document_filename,document_sha256,document_mime_type,notes)
                      VALUES(?,?,?,?,?,?,?,?,?)""",(rid,org_id,laboratory_id,code,issued_at,document_filename,document_sha256.lower() if document_sha256 else None,document_mime_type,notes or None))
        db.execute("INSERT INTO report_revisions(id,report_id,organization_id,version_number,revision_kind,reason) VALUES(?,?,?,1,'original','Registro inicial do laudo.')",(new_id(),rid,org_id))
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,actor_user_id) VALUES(?,?,?,?,?,current_actor_id())",(new_id(),org_id,"report",rid,"created"))
    return rid

def link_report_sample(org_id, report_id, sample_id, laboratory_sample_label):
    label=(laboratory_sample_label or "").strip()
    if not label: raise ValueError("Informe o código da amostra conforme aparece no laudo.")
    with transaction() as db:
        if not db.execute("SELECT 1 FROM reports WHERE id=? AND organization_id=? AND status='pending_review'",(report_id,org_id)).fetchone():
            raise ValueError("Laudo inexistente, de outra organização ou já encerrado.")
        if not db.execute("SELECT 1 FROM samples WHERE id=? AND organization_id=?",(sample_id,org_id)).fetchone():
            raise ValueError("Amostra interna inválida para a organização ativa.")
        db.execute("INSERT INTO report_samples(report_id,sample_id,laboratory_sample_label,link_status) VALUES(?,?,?,'pending')",(report_id,sample_id,label))
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,actor_user_id) VALUES(?,?,?,?,?,current_actor_id())",(new_id(),org_id,"report_sample",report_id,"sample_linked"))

def add_lab_result(org_id, report_id, sample_id, original_parameter_label, original_value_text, original_unit_text=None, notes=""):
    parameter=(original_parameter_label or "").strip(); value=(original_value_text or "").strip()
    if not parameter or not value: raise ValueError("Informe o parâmetro e o valor exatamente como apresentados no laudo.")
    rid=new_id()
    with transaction() as db:
        report=db.execute("SELECT status FROM reports WHERE id=? AND organization_id=?",(report_id,org_id)).fetchone()
        if not report or report["status"]!="pending_review": raise ValueError("Somente laudos em conferência podem receber resultados.")
        link=db.execute("SELECT link_status FROM report_samples WHERE report_id=? AND sample_id=?",(report_id,sample_id)).fetchone()
        if not link or link["link_status"]!="confirmed": raise ValueError("Confirme o vínculo entre a amostra interna e o laudo antes de registrar resultados.")
        revision=db.execute("SELECT id FROM report_revisions WHERE report_id=? AND is_current=1",(report_id,)).fetchone()
        if not revision: raise ValueError("La versão vigente do laudo não foi encontrada.")
        db.execute("""INSERT INTO lab_results(id,report_id,sample_id,original_parameter_label,original_value_text,original_unit_text,notes,report_revision_id)
                      VALUES(?,?,?,?,?,?,?,?)""",(rid,report_id,sample_id,parameter,value,(original_unit_text or "").strip() or None,notes or None,revision["id"]))
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,actor_user_id) VALUES(?,?,?,?,?,current_actor_id())",(new_id(),org_id,"lab_result",rid,"transcribed"))
    return rid

def review_report_sample(org_id, report_id, sample_id, accepted):
    status="confirmed" if accepted else "rejected"
    with transaction() as db:
        if not db.execute("SELECT 1 FROM reports WHERE id=? AND organization_id=? AND status='pending_review'",(report_id,org_id)).fetchone(): raise ValueError("Laudo não está disponível para conferência.")
        cur=db.execute("UPDATE report_samples SET link_status=? WHERE report_id=? AND sample_id=? AND EXISTS (SELECT 1 FROM samples s WHERE s.id=report_samples.sample_id AND s.organization_id=?)",(status,report_id,sample_id,org_id))
        if cur.rowcount!=1: raise ValueError("Vínculo laudo-amostra não encontrado.")
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,actor_user_id) VALUES(?,?,?,?,?,current_actor_id())",(new_id(),org_id,"report_sample",report_id,"link_"+status))

def review_lab_result(org_id, result_id, quality_status, notes=""):
    allowed={"accepted","accepted_with_warning","restricted","rejected_for_use"}
    if quality_status not in allowed: raise ValueError("Estado de conferência inválido.")
    with transaction() as db:
        row=db.execute("""SELECT r.id FROM lab_results lr JOIN reports r ON r.id=lr.report_id
                          JOIN report_samples rs ON rs.report_id=lr.report_id AND rs.sample_id=lr.sample_id\n                          WHERE lr.id=? AND r.organization_id=? AND r.status='pending_review' AND rs.link_status='confirmed'""",(result_id,org_id)).fetchone()
        if not row: raise ValueError("Resultado não encontrado, vínculo não confirmado ou laudo já encerrado.")
        db.execute("UPDATE lab_results SET quality_status=?,notes=COALESCE(?,notes) WHERE id=?",(quality_status,notes.strip() or None,result_id))
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,reason,actor_user_id) VALUES(?,?,?,?,?,?,current_actor_id())",(new_id(),org_id,"lab_result",result_id,"reviewed",notes.strip() or None))

def close_report_review(org_id, report_id, accepted, review_notes=""):
    with transaction() as db:
        report=db.execute("SELECT status FROM reports WHERE id=? AND organization_id=?",(report_id,org_id)).fetchone()
        if not report or report["status"]!="pending_review": raise ValueError("Laudo não está pendente de conferência.")
        pending_links=db.execute("SELECT COUNT(*) FROM report_samples WHERE report_id=? AND link_status='pending'",(report_id,)).fetchone()[0]
        pending_results=db.execute("SELECT COUNT(*) FROM lab_results WHERE report_id=? AND quality_status='unreviewed'",(report_id,)).fetchone()[0]
        if pending_links or pending_results: raise ValueError("Conclua a conferência de todos os vínculos e resultados antes de encerrar o laudo.")
        if accepted and not db.execute("SELECT 1 FROM report_samples WHERE report_id=? AND link_status='confirmed' LIMIT 1",(report_id,)).fetchone():
            raise ValueError("Um laudo aceito precisa ter ao menos uma amostra confirmada.")
        status="accepted" if accepted else "rejected"
        db.execute("UPDATE reports SET status=?,reviewed_at=CURRENT_TIMESTAMP,review_notes=? WHERE id=?",(status,review_notes.strip() or None,report_id))
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,reason,actor_user_id) VALUES(?,?,?,?,?,?,current_actor_id())",(new_id(),org_id,"report",report_id,status,review_notes.strip() or None))

def list_operational_audit_events(org_id, limit=200):
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1 or limit > 1000:
        raise ValueError("O limite deve estar entre 1 e 1000 eventos.")
    with transaction() as db:
        return db.execute(
            """SELECT e.id,e.entity_type,e.entity_id,e.action,e.reason,e.occurred_at,
                      e.actor_user_id,u.username AS actor_username,
                      u.display_name AS actor_display_name
               FROM audit_events e
               LEFT JOIN users u ON u.id=e.actor_user_id
               WHERE e.organization_id=?
               ORDER BY e.occurred_at DESC,e.id DESC LIMIT ?""",
            (org_id,limit),
        ).fetchall()


def list_laboratories(org_id):
    with transaction() as db: return db.execute("SELECT * FROM laboratories WHERE organization_id=? ORDER BY name",(org_id,)).fetchall()

def list_reports(org_id):
    with transaction() as db:
        return db.execute("""SELECT r.*,l.name AS laboratory_name,COUNT(DISTINCT rs.sample_id) AS linked_samples,COUNT(DISTINCT lr.id) AS result_count
                             FROM reports r LEFT JOIN laboratories l ON l.id=r.laboratory_id
                             LEFT JOIN report_samples rs ON rs.report_id=r.id LEFT JOIN lab_results lr ON lr.report_id=r.id
                             WHERE r.organization_id=? GROUP BY r.id ORDER BY r.received_at DESC""",(org_id,)).fetchall()

def list_report_samples(org_id, report_id):
    with transaction() as db:
        return db.execute("""SELECT rs.*,s.sample_code,s.depth_top_cm,s.depth_bottom_cm FROM report_samples rs
                             JOIN reports r ON r.id=rs.report_id JOIN samples s ON s.id=rs.sample_id
                             WHERE r.organization_id=? AND rs.report_id=? ORDER BY s.sample_code""",(org_id,report_id)).fetchall()

def list_lab_results(org_id, report_id):
    with transaction() as db:
        return db.execute("""SELECT lr.* FROM lab_results lr JOIN reports r ON r.id=lr.report_id
                             WHERE r.organization_id=? AND lr.report_id=? ORDER BY lr.created_at,lr.id""",(org_id,report_id)).fetchall()


def list_report_revisions(org_id, report_id):
    with transaction() as db:
        return db.execute("""SELECT rr.*,CASE WHEN rr.is_current=1 THEN 'vigente' ELSE 'substituída' END AS version_status
                             FROM report_revisions rr JOIN reports r ON r.id=rr.report_id
                             WHERE rr.organization_id=? AND rr.report_id=?
                             ORDER BY rr.version_number DESC""",(org_id,report_id)).fetchall()


# Catálogo técnico: registros começam em rascunho e não são usados
# operacionalmente até aprovação explícita e rastreável.
def create_technical_source(title, institution=None, authors=None, edition=None,
                            publication_year=None, identifier=None, url=None,
                            locator=None, accessed_at=None, notes=None):
    title=(title or "").strip()
    if not title: raise ValueError("Informe o título da fonte técnica.")
    if publication_year is not None and not 1000 <= int(publication_year) <= 2200:
        raise ValueError("Ano de publicação inválido.")
    rid=new_id()
    with transaction() as db:
        db.execute("""INSERT INTO technical_sources(
            id,title,institution,authors,edition,publication_year,identifier,url,
            locator,accessed_at,notes,verification_status)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,'unverified')""",
            (rid,title,institution,authors,edition,publication_year,identifier,url,
             locator,accessed_at,notes))
    return rid


def verify_technical_source(source_id, verification_status, reviewer_label, reason):
    allowed={"under_review","verified","rejected"}
    reviewer=(reviewer_label or "").strip()
    reason=(reason or "").strip()
    if verification_status not in allowed:
        raise ValueError("Estado de verificação da fonte inválido.")
    if not reviewer or not reason:
        raise ValueError("Identifique o revisor e registre a justificativa da verificação.")
    with transaction() as db:
        row=db.execute("SELECT id,verification_status FROM technical_sources WHERE id=?",(source_id,)).fetchone()
        if not row: raise ValueError("Fonte técnica não encontrada.")
        if row["verification_status"]==verification_status:
            raise ValueError("A fonte já está nesse estado; registre uma nova revisão somente quando houver nova avaliação.")
        changed=db.execute(
            """UPDATE technical_sources
               SET verification_status=?,reviewer_label=?,review_reason=?
               WHERE id=? AND verification_status=?""",
            (verification_status,reviewer,reason,source_id,row["verification_status"]),
        )
        if changed.rowcount != 1:
            raise ValueError("A fonte mudou durante a revisão; recarregue o catálogo.")
    return None


def list_technical_source_reviews(source_id):
    with transaction() as db:
        return db.execute("""SELECT * FROM technical_source_reviews
          WHERE source_id=? ORDER BY created_at DESC,id DESC""",(source_id,)).fetchall()


def create_catalog_item(table, code, name, dimension=None, description=None, unit_name=None, definition=None):
    definitions={
        "matrices":("name","description"),
        "parameters":("preferred_name","description"),
        "measurement_units":("symbol","name","dimension","definition"),
    }
    if table not in definitions: raise ValueError("Tipo de item de catálogo inválido.")
    code=(code or "").strip(); name=(name or "").strip()
    if not code or not name: raise ValueError("Código e nome/símbolo são obrigatórios.")
    rid=new_id()
    with transaction() as db:
        if table=="matrices":
            db.execute("INSERT INTO matrices(id,code,name,description,status) VALUES(?,?,?,?, 'draft')",
                       (rid,code,name,description))
        elif table=="parameters":
            db.execute("INSERT INTO parameters(id,code,preferred_name,dimension,description,status) VALUES(?,?,?,?,?,'draft')",
                       (rid,code,name,dimension,description))
        else:
            unit_label=(unit_name or "").strip()
            if not unit_label: raise ValueError("Informe o nome por extenso da unidade.")
            db.execute("INSERT INTO measurement_units(id,code,symbol,name,dimension,definition,status) VALUES(?,?,?,?,?,?, 'draft')",
                       (rid,code,name,unit_label,dimension,definition))
    return rid


def create_analytical_method(code, name, source_id, description=None,
                             version_label=None, limitations=None):
    code=(code or "").strip(); name=(name or "").strip()
    if not code or not name: raise ValueError("Código e nome do método são obrigatórios.")
    rid=new_id()
    with transaction() as db:
        source=db.execute("SELECT verification_status FROM technical_sources WHERE id=?",(source_id,)).fetchone()
        if not source: raise ValueError("Fonte técnica não encontrada.")
        db.execute("""INSERT INTO analytical_methods(
            id,code,name,description,source_id,version_label,limitations,status)
            VALUES(?,?,?,?,?,?,?,'draft')""",
            (rid,code,name,description,source_id,version_label,limitations))
    return rid


def set_catalog_item_status(table, item_id, status, reviewer_label=None, reason=None):
    if table not in {"matrices","parameters","measurement_units","analytical_methods"}:
        raise ValueError("Tipo de item de catálogo inválido.")
    if status not in {"under_review","approved","suspended","obsolete"}:
        raise ValueError("Estado de catálogo inválido.")
    reviewer=(reviewer_label or "").strip()
    reason=(reason or "").strip()
    if not reviewer or not reason:
        raise ValueError("Toda mudança de estado exige revisor e justificativa.")
    with transaction() as db:
        row=db.execute(f"SELECT * FROM {table} WHERE id=?",(item_id,)).fetchone()
        if not row: raise ValueError("Item de catálogo não encontrado.")
        if row["status"]==status:
            raise ValueError("O item já está nesse estado.")
        if row["status"]=="obsolete":
            raise ValueError("Versão obsoleta é terminal; crie uma sucessora em vez de reativar o mesmo registro.")
        if status=="approved" and table=="analytical_methods":
            source=db.execute("SELECT verification_status FROM technical_sources WHERE id=?",(row["source_id"],)).fetchone()
            if not source or source["verification_status"]!="verified":
                raise ValueError("Método exige fonte técnica verificada.")
        changed = db.execute(f"UPDATE {table} SET status=?,reviewer_label=?,review_reason=? WHERE id=? AND status=?",
                             (status,reviewer,reason,item_id,row["status"]))
        if changed.rowcount != 1:
            raise ValueError("O item mudou durante a revisão; recarregue o catálogo.")


def list_catalog_item_reviews(table, item_id):
    if table not in {"matrices","parameters","measurement_units","analytical_methods"}:
        raise ValueError("Tipo de item de catálogo inválido.")
    with transaction() as db:
        return db.execute("""SELECT * FROM catalog_item_reviews
            WHERE entity_type=? AND entity_id=? ORDER BY created_at DESC,id DESC""",
            (table,item_id)).fetchall()


def list_analytical_compatibility_reviews(compatibility_id):
    with transaction() as db:
        return db.execute("""SELECT * FROM analytical_compatibility_reviews
            WHERE compatibility_id=? ORDER BY created_at DESC,id DESC""",
            (compatibility_id,)).fetchall()



def create_catalog_item_version(table, source_item_id, new_code,
                                reviewer_label, reason, changes=None):
    """Cria sucessora em rascunho e aposenta a versão anterior na mesma transação."""
    definitions = {
        "matrices": ("name", "description"),
        "parameters": ("preferred_name", "dimension", "description"),
        "measurement_units": ("symbol", "name", "dimension", "definition"),
        "analytical_methods": ("name", "description", "source_id", "version_label", "limitations"),
    }
    if table not in definitions:
        raise ValueError("Tipo de item de catálogo inválido.")
    reviewer = (reviewer_label or "").strip()
    reason = (reason or "").strip()
    code = (new_code or "").strip()
    if not reviewer or not reason:
        raise ValueError("A criação de versão exige revisor e justificativa.")
    if not code:
        raise ValueError("Informe um novo código para a versão.")
    changes = {} if changes is None else changes
    if not isinstance(changes, dict) or set(changes) - set(definitions[table]):
        raise ValueError("Metadados de versão contêm campos não permitidos.")
    clean_changes = {}
    for key, value in changes.items():
        clean_changes[key] = value.strip() if isinstance(value, str) else value
    rid = new_id()
    with transaction() as db:
        row = db.execute(f"SELECT * FROM {table} WHERE id=?", (source_item_id,)).fetchone()
        if not row:
            raise ValueError("Versão de origem não encontrada.")
        if row["status"] not in {"approved", "suspended"}:
            raise ValueError("Somente item aprovado ou suspenso pode originar nova versão.")
        if db.execute(f"SELECT 1 FROM {table} WHERE supersedes_id=?", (source_item_id,)).fetchone():
            raise ValueError("Esta versão já possui uma sucessora.")
        values = {column: row[column] for column in definitions[table]}
        values.update(clean_changes)
        values["code"] = code
        required = {
            "matrices": ("name",),
            "parameters": ("preferred_name",),
            "measurement_units": ("symbol", "name"),
            "analytical_methods": ("name", "source_id"),
        }[table]
        if any(values.get(key) is None or (isinstance(values.get(key), str) and not values[key]) for key in required):
            raise ValueError("Os metadados obrigatórios da nova versão não podem ficar vazios.")
        version = int(row["version_number"]) + 1
        changed = db.execute(
            f"UPDATE {table} SET status='obsolete',reviewer_label=?,review_reason=? WHERE id=? AND status=?",
            (reviewer, reason, source_item_id, row["status"]),
        )
        if changed.rowcount != 1:
            raise ValueError("O item mudou durante a criação da nova versão; recarregue o catálogo.")
        columns = ["id", "code", *definitions[table], "status", "version_number", "supersedes_id"]
        params = [rid, code, *(values[column] for column in definitions[table]),
                  "draft", version, source_item_id]
        placeholders = ",".join("?" for _ in columns)
        db.execute(
            f"INSERT INTO {table}({','.join(columns)}) VALUES({placeholders})",
            params,
        )
    return rid


def create_analytical_compatibility_version(compatibility_id, reviewer_label,
                                            reason, changes=None):
    """Cria versão sucessora da compatibilidade sem alterar vínculos laboratoriais antigos."""
    allowed = {
        "matrix_id", "parameter_id", "method_id", "input_unit_id",
        "normalized_unit_id", "source_id", "conditions", "limitations",
        "valid_from", "valid_until",
    }
    reviewer = (reviewer_label or "").strip()
    reason = (reason or "").strip()
    if not reviewer or not reason:
        raise ValueError("A criação de versão exige revisor e justificativa.")
    changes = {} if changes is None else changes
    if not isinstance(changes, dict) or set(changes) - allowed:
        raise ValueError("Metadados da compatibilidade contêm campos não permitidos.")
    clean = {key: (value.strip() if isinstance(value, str) else value)
             for key, value in changes.items()}
    rid = new_id()
    with transaction() as db:
        row = db.execute(
            "SELECT * FROM analytical_compatibilities WHERE id=?",
            (compatibility_id,),
        ).fetchone()
        if not row:
            raise ValueError("Compatibilidade de origem não encontrada.")
        if row["status"] not in {"approved", "suspended"}:
            raise ValueError("Somente compatibilidade aprovada ou suspensa pode originar nova versão.")
        if db.execute(
            "SELECT 1 FROM analytical_compatibilities WHERE supersedes_id=?",
            (compatibility_id,),
        ).fetchone():
            raise ValueError("Esta compatibilidade já possui uma sucessora.")
        values = {key: row[key] for key in allowed}
        values.update(clean)
        if values["valid_from"] and values["valid_until"] and values["valid_until"] < values["valid_from"]:
            raise ValueError("A vigência final não pode anteceder a inicial.")
        version = int(row["version_number"]) + 1
        changed = db.execute(
            """UPDATE analytical_compatibilities
               SET status='obsolete',reviewer_label=?,review_reason=?,reviewed_at=CURRENT_TIMESTAMP
               WHERE id=? AND status=?""",
            (reviewer, reason, compatibility_id, row["status"]),
        )
        if changed.rowcount != 1:
            raise ValueError("A compatibilidade mudou durante a criação da nova versão; recarregue o catálogo.")
        columns = [
            "id", "matrix_id", "parameter_id", "method_id", "input_unit_id",
            "normalized_unit_id", "source_id", "conditions", "limitations",
            "version_number", "valid_from", "valid_until", "status", "supersedes_id",
        ]
        params = [
            rid, values["matrix_id"], values["parameter_id"], values["method_id"],
            values["input_unit_id"], values["normalized_unit_id"], values["source_id"],
            values["conditions"], values["limitations"], version,
            values["valid_from"], values["valid_until"], "draft", compatibility_id,
        ]
        db.execute(
            f"INSERT INTO analytical_compatibilities({','.join(columns)}) VALUES({','.join('?' for _ in columns)})",
            params,
        )
    return rid


def list_catalog_item_versions(table, item_id):
    if table not in {"matrices", "parameters", "measurement_units", "analytical_methods"}:
        raise ValueError("Tipo de item de catálogo inválido.")
    with transaction() as db:
        return db.execute(
            f"""WITH RECURSIVE ancestors(id,supersedes_id) AS (
                SELECT id,supersedes_id FROM {table} WHERE id=?
                UNION ALL
                SELECT parent.id,parent.supersedes_id FROM {table} parent
                JOIN ancestors ON ancestors.supersedes_id=parent.id
            ),
            root(id) AS (SELECT id FROM ancestors WHERE supersedes_id IS NULL LIMIT 1),
            lineage(id,depth) AS (
                SELECT id,0 FROM root
                UNION ALL
                SELECT child.id,lineage.depth+1 FROM {table} child
                JOIN lineage ON child.supersedes_id=lineage.id
            )
            SELECT item.*,lineage.depth FROM {table} item
            JOIN lineage ON lineage.id=item.id ORDER BY lineage.depth""",
            (item_id,),
        ).fetchall()


def list_analytical_compatibility_versions(compatibility_id):
    with transaction() as db:
        return db.execute(
            """WITH RECURSIVE ancestors(id,supersedes_id) AS (
                SELECT id,supersedes_id FROM analytical_compatibilities WHERE id=?
                UNION ALL
                SELECT parent.id,parent.supersedes_id FROM analytical_compatibilities parent
                JOIN ancestors ON ancestors.supersedes_id=parent.id
            ),
            root(id) AS (SELECT id FROM ancestors WHERE supersedes_id IS NULL LIMIT 1),
            lineage(id,depth) AS (
                SELECT id,0 FROM root
                UNION ALL
                SELECT child.id,lineage.depth+1 FROM analytical_compatibilities child
                JOIN lineage ON child.supersedes_id=lineage.id
            )
            SELECT item.*,lineage.depth FROM analytical_compatibilities item
            JOIN lineage ON lineage.id=item.id ORDER BY lineage.depth""",
            (compatibility_id,),
        ).fetchall()



def update_catalog_item_metadata(table, item_id, changes, reviewer_label, reason):
    """Edita metadados somente em rascunho; o trigger v13 grava o antes/depois."""
    definitions = {
        "matrices": {"code", "name", "description"},
        "parameters": {"code", "preferred_name", "dimension", "description"},
        "measurement_units": {"code", "symbol", "name", "dimension", "definition"},
        "analytical_methods": {"code", "name", "description", "source_id", "version_label", "limitations"},
    }
    if table not in definitions:
        raise ValueError("Tipo de item de catálogo inválido.")
    if not isinstance(changes, dict) or not changes or set(changes) - definitions[table]:
        raise ValueError("Informe somente metadados permitidos para o item.")
    reviewer = (reviewer_label or "").strip()
    reason = (reason or "").strip()
    if not reviewer or not reason:
        raise ValueError("A edição de metadados exige revisor e justificativa.")
    clean = {key: (value.strip() if isinstance(value, str) else value)
             for key, value in changes.items()}
    with transaction() as db:
        row = db.execute(f"SELECT status FROM {table} WHERE id=?", (item_id,)).fetchone()
        if not row:
            raise ValueError("Item de catálogo não encontrado.")
        if row["status"] != "draft":
            raise ValueError("Somente itens em rascunho podem ter metadados editados; crie nova versão após aprovação.")
        assignments = ",".join(f"{key}=?" for key in clean)
        db.execute(
            f"UPDATE {table} SET {assignments},reviewer_label=?,review_reason=? WHERE id=?",
            [*clean.values(), reviewer, reason, item_id],
        )


def update_analytical_compatibility_metadata(compatibility_id, changes,
                                             reviewer_label, reason):
    allowed = {
        "matrix_id", "parameter_id", "method_id", "input_unit_id",
        "normalized_unit_id", "source_id", "conditions", "limitations",
        "valid_from", "valid_until",
    }
    if not isinstance(changes, dict) or not changes or set(changes) - allowed:
        raise ValueError("Informe somente metadados permitidos para a compatibilidade.")
    reviewer = (reviewer_label or "").strip()
    reason = (reason or "").strip()
    if not reviewer or not reason:
        raise ValueError("A edição de metadados exige revisor e justificativa.")
    clean = {key: (value.strip() if isinstance(value, str) else value)
             for key, value in changes.items()}
    with transaction() as db:
        row = db.execute(
            "SELECT status,valid_from,valid_until FROM analytical_compatibilities WHERE id=?",
            (compatibility_id,),
        ).fetchone()
        if not row:
            raise ValueError("Compatibilidade não encontrada.")
        if row["status"] != "draft":
            raise ValueError("Somente compatibilidades em rascunho podem ter metadados editados.")
        valid_from = clean.get("valid_from", row["valid_from"])
        valid_until = clean.get("valid_until", row["valid_until"])
        if valid_from and valid_until and valid_until < valid_from:
            raise ValueError("A vigência final não pode anteceder a inicial.")
        assignments = ",".join(f"{key}=?" for key in clean)
        db.execute(
            f"UPDATE analytical_compatibilities SET {assignments},reviewer_label=?,review_reason=? WHERE id=?",
            [*clean.values(), reviewer, reason, compatibility_id],
        )


def list_catalog_item_metadata_reviews(entity_type, entity_id):
    allowed = {"matrices", "parameters", "measurement_units",
               "analytical_methods", "analytical_compatibilities"}
    if entity_type not in allowed:
        raise ValueError("Tipo de item de catálogo inválido.")
    with transaction() as db:
        return db.execute(
            """SELECT * FROM catalog_item_metadata_reviews
               WHERE entity_type=? AND entity_id=? ORDER BY created_at DESC,id DESC""",
            (entity_type, entity_id),
        ).fetchall()


def create_analytical_compatibility(matrix_id, parameter_id, method_id,
                                    input_unit_id, normalized_unit_id=None,
                                    source_id=None, conditions=None, limitations=None,
                                    version_number=1, valid_from=None, valid_until=None):
    if int(version_number)!=1: raise ValueError("Uma compatibilidade inicial deve começar em v1; use create_analytical_compatibility_version para sucessoras.")
    if valid_from and valid_until and valid_until<valid_from:
        raise ValueError("A vigência final não pode anteceder a inicial.")
    rid=new_id()
    with transaction() as db:
        matrix=db.execute("SELECT status FROM matrices WHERE id=?",(matrix_id,)).fetchone()
        parameter=db.execute("SELECT status,dimension FROM parameters WHERE id=?",(parameter_id,)).fetchone()
        method=db.execute("SELECT status,source_id FROM analytical_methods WHERE id=?",(method_id,)).fetchone()
        input_unit=db.execute("SELECT status,dimension FROM measurement_units WHERE id=?",(input_unit_id,)).fetchone()
        if not all((matrix,parameter,method,input_unit)):
            raise ValueError("Matriz, parâmetro, método e unidade de entrada devem existir.")
        if normalized_unit_id:
            normalized=db.execute("SELECT status,dimension FROM measurement_units WHERE id=?",(normalized_unit_id,)).fetchone()
            if not normalized: raise ValueError("Unidade normalizada não encontrada.")
        else:
            normalized=None
        if source_id and not db.execute("SELECT 1 FROM technical_sources WHERE id=?",(source_id,)).fetchone():
            raise ValueError("Fonte técnica da compatibilidade não encontrada.")
        db.execute("""INSERT INTO analytical_compatibilities(
            id,matrix_id,parameter_id,method_id,input_unit_id,normalized_unit_id,
            source_id,conditions,limitations,version_number,valid_from,valid_until,status)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,'draft')""",
            (rid,matrix_id,parameter_id,method_id,input_unit_id,normalized_unit_id,
             source_id,conditions,limitations,int(version_number),valid_from,valid_until))
    return rid


def review_analytical_compatibility(compatibility_id, approved, reviewer_label,
                                    reason=None, reviewed_at=None):
    reviewer=(reviewer_label or "").strip()
    reason=(reason or "").strip()
    if not reviewer or not reason:
        raise ValueError("A revisão da compatibilidade exige revisor e justificativa.")
    with transaction() as db:
        row=db.execute("""SELECT ac.*,m.status AS matrix_status,p.status AS parameter_status,
            p.dimension AS parameter_dimension,am.status AS method_status,am.source_id AS method_source_id,
            iu.status AS input_status,iu.dimension AS input_dimension,
            nu.status AS normalized_status,nu.dimension AS normalized_dimension
            FROM analytical_compatibilities ac
            JOIN matrices m ON m.id=ac.matrix_id
            JOIN parameters p ON p.id=ac.parameter_id
            JOIN analytical_methods am ON am.id=ac.method_id
            JOIN measurement_units iu ON iu.id=ac.input_unit_id
            LEFT JOIN measurement_units nu ON nu.id=ac.normalized_unit_id
            WHERE ac.id=?""",(compatibility_id,)).fetchone()
        if not row: raise ValueError("Compatibilidade analítica não encontrada.")
        can_suspend_approved = row["status"]=="approved" and not approved
        if row["status"] not in {"draft","under_review"} and not can_suspend_approved:
            raise ValueError("Somente compatibilidades em rascunho/sob revisão podem ser decididas; uma aprovada só pode ser suspensa.")
        status="approved" if approved else "suspended"
        if approved:
            if any(row[k]!="approved" for k in
                   ("matrix_status","parameter_status","method_status","input_status")):
                raise ValueError("Todos os itens relacionados precisam estar aprovados.")
            source_id=row["source_id"] or row["method_source_id"]
            source=db.execute("SELECT verification_status FROM technical_sources WHERE id=?",(source_id,)).fetchone() if source_id else None
            if not source or source["verification_status"]!="verified":
                raise ValueError("Compatibilidade exige fonte técnica verificada.")
            if row["parameter_dimension"] and row["input_dimension"] and row["parameter_dimension"]!=row["input_dimension"]:
                raise ValueError("A dimensão da unidade de entrada não corresponde ao parâmetro.")
            if row["normalized_unit_id"]:
                if row["normalized_status"]!="approved":
                    raise ValueError("A unidade normalizada precisa estar aprovada.")
                if row["input_dimension"] and row["normalized_dimension"] and row["input_dimension"]!=row["normalized_dimension"]:
                    raise ValueError("Unidades de dimensões diferentes não podem ser associadas.")
        changed=db.execute("""UPDATE analytical_compatibilities
            SET status=?,reviewer_label=?,review_reason=?,reviewed_at=COALESCE(?,CURRENT_TIMESTAMP)
            WHERE id=? AND status=?""",
            (status,reviewer,reason,reviewed_at,compatibility_id,row["status"]))
        if changed.rowcount != 1:
            raise ValueError("A compatibilidade mudou durante a revisão; recarregue o catálogo.")



def export_catalog_audit_history_json():
    """Exporta todas as trilhas do catálogo em JSON legível, sem alterar registros."""
    sources = (
        ("technical_source_reviews", "technical_source_review"),
        ("catalog_item_reviews", "catalog_item_status_review"),
        ("analytical_compatibility_reviews", "compatibility_status_review"),
        ("catalog_item_metadata_reviews", "catalog_item_metadata_edit"),
    )
    events = []
    with transaction() as db:
        for table, event_type in sources:
            rows = db.execute(
                f"SELECT * FROM {table} ORDER BY created_at,id"
            ).fetchall()
            for row in rows:
                event = dict(row)
                event["event_type"] = event_type
                events.append(event)
    events.sort(key=lambda event: (event.get("created_at") or "", event.get("id") or ""))
    return json.dumps(
        {"format": "agrointel-catalog-audit", "format_version": 1, "events": events},
        ensure_ascii=False,
        indent=2,
    )


def list_technical_catalog():
    with transaction() as db:
        return {
            "sources":db.execute("SELECT * FROM technical_sources ORDER BY title").fetchall(),
            "matrices":db.execute("SELECT * FROM matrices ORDER BY code").fetchall(),
            "parameters":db.execute("SELECT * FROM parameters ORDER BY code").fetchall(),
            "units":db.execute("SELECT * FROM measurement_units ORDER BY code").fetchall(),
            "methods":db.execute("SELECT * FROM analytical_methods ORDER BY code").fetchall(),
            "compatibilities":db.execute("SELECT * FROM analytical_compatibilities ORDER BY created_at DESC").fetchall(),
        }


# Vínculo explícito entre resultado transcrito e compatibilidade do catálogo.
def create_lab_result_catalog_link(org_id, result_id, compatibility_id, reason):
    reason=(reason or "").strip()
    if not reason: raise ValueError("Informe a justificativa para propor o vínculo.")
    rid=new_id()
    with transaction() as db:
        result=db.execute("""SELECT lr.quality_status,r.status AS report_status
            FROM lab_results lr JOIN reports r ON r.id=lr.report_id
            WHERE lr.id=? AND r.organization_id=?""",(result_id,org_id)).fetchone()
        if not result: raise ValueError("Resultado não encontrado nesta organização.")
        if result["report_status"]!="accepted" or result["quality_status"] not in {"accepted","accepted_with_warning"}:
            raise ValueError("Somente resultados aceitos na conferência laboratorial podem receber proposta de associação.")
        compatibility=db.execute("""SELECT id,version_number,status,valid_from,valid_until
            FROM analytical_compatibilities WHERE id=?""",(compatibility_id,)).fetchone()
        if not compatibility or compatibility["status"]!="approved":
            raise ValueError("A compatibilidade analítica precisa existir e estar aprovada.")
        today=db.execute("SELECT date('now')").fetchone()[0]
        if compatibility["valid_from"] and compatibility["valid_from"]>today:
            raise ValueError("A compatibilidade ainda não está vigente.")
        if compatibility["valid_until"] and compatibility["valid_until"]<today:
            raise ValueError("A vigência da compatibilidade terminou.")
        db.execute("""INSERT INTO lab_result_catalog_links(
            id,organization_id,lab_result_id,compatibility_id,compatibility_version,reason)
            VALUES(?,?,?,?,?,?)""",(rid,org_id,result_id,compatibility_id,compatibility["version_number"],reason))
        db.execute("""INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,reason,actor_user_id)
            VALUES(?,?,?,?,?,?,current_actor_id())""",(new_id(),org_id,"lab_result_catalog_link",rid,"proposed",reason))
    return rid


def review_lab_result_catalog_link(org_id, link_id, approved, reviewer_label, reason=None):
    reviewer=(reviewer_label or "").strip()
    if not reviewer: raise ValueError("Identifique o revisor responsável pela associação.")
    with transaction() as db:
        link=db.execute("""SELECT l.*,lr.quality_status,r.status AS report_status,
            ac.status AS compatibility_status,ac.version_number AS current_compatibility_version,
            ac.valid_from,ac.valid_until
            FROM lab_result_catalog_links l
            JOIN lab_results lr ON lr.id=l.lab_result_id
            JOIN reports r ON r.id=lr.report_id
            JOIN analytical_compatibilities ac ON ac.id=l.compatibility_id
            WHERE l.id=? AND l.organization_id=? AND r.organization_id=?""",
            (link_id,org_id,org_id)).fetchone()
        if not link or link["status"]!="pending_review":
            raise ValueError("Proposta de associação não encontrada ou já revisada.")
        status="approved" if approved else "rejected"
        if approved:
            if link["report_status"]!="accepted" or link["quality_status"] not in {"accepted","accepted_with_warning"}:
                raise ValueError("O resultado deixou de atender aos critérios de aceitação laboratorial.")
            if link["compatibility_status"]!="approved" or link["current_compatibility_version"]!=link["compatibility_version"]:
                raise ValueError("A compatibilidade foi alterada ou deixou de estar aprovada; revise a proposta.")
            today=db.execute("SELECT date('now')").fetchone()[0]
            if (link["valid_from"] and link["valid_from"]>today) or (link["valid_until"] and link["valid_until"]<today):
                raise ValueError("A compatibilidade não está vigente na data da revisão.")
        db.execute("""UPDATE lab_result_catalog_links SET status=?,reviewer_label=?,
            reviewed_at=CURRENT_TIMESTAMP WHERE id=? AND status='pending_review'""",
            (status,reviewer,link_id))
        db.execute("""INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,reason,actor_user_id)
            VALUES(?,?,?,?,?,?,current_actor_id())""",(new_id(),org_id,"lab_result_catalog_link",link_id,status,(reason or "").strip() or None))


def list_lab_result_catalog_links(org_id, result_id=None):
    with transaction() as db:
        sql="""SELECT l.*,lr.original_parameter_label,lr.original_value_text,lr.original_unit_text,
            ac.matrix_id,ac.parameter_id,ac.method_id,ac.input_unit_id,ac.normalized_unit_id,
            ac.version_number AS catalog_version
            FROM lab_result_catalog_links l
            JOIN lab_results lr ON lr.id=l.lab_result_id
            JOIN reports r ON r.id=lr.report_id
            JOIN analytical_compatibilities ac ON ac.id=l.compatibility_id
            WHERE l.organization_id=? AND r.organization_id=?"""
        args=[org_id,org_id]
        if result_id:
            sql+=" AND l.lab_result_id=?"; args.append(result_id)
        return db.execute(sql+" ORDER BY l.created_at DESC",args).fetchall()


# Conversão decimal declarativa: sem eval, execução de fórmulas ou inferência de unidade.
def create_unit_conversion_rule(source_unit_id, target_unit_id, factor_decimal,
                                source_id, reason, offset_decimal="0",
                                version_number=1, valid_from=None, valid_until=None):
    reason=(reason or "").strip()
    if not reason: raise ValueError("Informe a justificativa da regra de conversão.")
    try:
        factor=Decimal(str(factor_decimal)); offset=Decimal(str(offset_decimal))
    except InvalidOperation:
        raise ValueError("Fator e deslocamento devem ser números decimais válidos.")
    if not factor.is_finite() or not offset.is_finite() or factor==0:
        raise ValueError("Fator deve ser finito e diferente de zero; deslocamento deve ser finito.")
    if int(version_number)<1: raise ValueError("A versão deve ser maior que zero.")
    if valid_from and valid_until and valid_until<valid_from:
        raise ValueError("A vigência final não pode anteceder a inicial.")
    rid=new_id()
    with transaction() as db:
        source=db.execute("SELECT verification_status FROM technical_sources WHERE id=?",(source_id,)).fetchone()
        a=db.execute("SELECT dimension FROM measurement_units WHERE id=?",(source_unit_id,)).fetchone()
        b=db.execute("SELECT dimension FROM measurement_units WHERE id=?",(target_unit_id,)).fetchone()
        if not source or not a or not b: raise ValueError("Fonte e unidades devem existir.")
        if a["dimension"]!=b["dimension"]:
            raise ValueError("Conversão entre dimensões diferentes é proibida.")
        db.execute("""INSERT INTO unit_conversion_rules(
          id,source_unit_id,target_unit_id,factor_decimal,offset_decimal,source_id,
          version_number,valid_from,valid_until,reason)
          VALUES(?,?,?,?,?,?,?,?,?,?)""",
          (rid,source_unit_id,target_unit_id,str(factor),str(offset),source_id,
           int(version_number),valid_from,valid_until,reason))
    return rid


def review_unit_conversion_rule(rule_id, approved, reviewer_label):
    reviewer=(reviewer_label or "").strip()
    if not reviewer: raise ValueError("Identifique o revisor da regra.")
    with transaction() as db:
        row=db.execute("""SELECT cr.*,su.dimension AS source_dimension,tu.dimension AS target_dimension,
          su.status AS source_unit_status,tu.status AS target_unit_status,
          ts.verification_status FROM unit_conversion_rules cr
          JOIN measurement_units su ON su.id=cr.source_unit_id
          JOIN measurement_units tu ON tu.id=cr.target_unit_id
          JOIN technical_sources ts ON ts.id=cr.source_id WHERE cr.id=?""",(rule_id,)).fetchone()
        if not row: raise ValueError("Regra de conversão não encontrada.")
        if row["status"]!="draft":
            raise ValueError("A regra já foi revisada; crie uma nova versão em vez de sobrescrevê-la.")
        if approved and (row["verification_status"]!="verified" or
                         row["source_unit_status"]!="approved" or row["target_unit_status"]!="approved" or
                         row["source_dimension"]!=row["target_dimension"]):
            raise ValueError("Aprovação exige fonte verificada, unidades aprovadas e dimensões idênticas.")
        today=db.execute("SELECT date('now')").fetchone()[0]
        if approved and ((row["valid_from"] and row["valid_from"]>today) or
                         (row["valid_until"] and row["valid_until"]<today)):
            raise ValueError("A regra não está vigente.")
        db.execute("""UPDATE unit_conversion_rules SET status=?,reviewer_label=?,
          reviewed_at=CURRENT_TIMESTAMP WHERE id=? AND status='draft'""",
          ("approved" if approved else "rejected",reviewer,rule_id))


def _parse_decimal_result(value_text):
    raw=(value_text or "").strip().replace(" ","")
    if not raw or not re.fullmatch(r"[+-]?(?:[0-9]+(?:[.,][0-9]+)?|[.,][0-9]+)",raw):
        raise ValueError("Valor não é um número decimal inequívoco; mantenha-o para revisão manual.")
    try: value=Decimal(raw.replace(",","."))
    except InvalidOperation: raise ValueError("Valor decimal inválido.")
    if not value.is_finite(): raise ValueError("Valor deve ser finito.")
    return value


def create_lab_result_normalization(org_id, result_id, catalog_link_id,
                                    reason, conversion_rule_id=None):
    reason=(reason or "").strip()
    if not reason: raise ValueError("Informe a justificativa da normalização.")
    rid=new_id()
    with transaction() as db:
        row=db.execute("""SELECT lr.original_value_text,lr.original_unit_text,
          l.status AS link_status,l.compatibility_version,ac.version_number,
          ac.input_unit_id,ac.normalized_unit_id,iu.symbol AS input_symbol
          FROM lab_results lr JOIN reports r ON r.id=lr.report_id
          JOIN lab_result_catalog_links l ON l.lab_result_id=lr.id
          JOIN analytical_compatibilities ac ON ac.id=l.compatibility_id
          JOIN measurement_units iu ON iu.id=ac.input_unit_id
          WHERE lr.id=? AND l.id=? AND l.organization_id=? AND r.organization_id=?""",
          (result_id,catalog_link_id,org_id,org_id)).fetchone()
        if not row or row["link_status"]!="approved" or row["version_number"]!=row["compatibility_version"]:
            raise ValueError("A normalização exige associação aprovada e versão vigente.")
        source_value=_parse_decimal_result(row["original_value_text"])
        target_unit=row["normalized_unit_id"] or row["input_unit_id"]
        rule_version=None
        if conversion_rule_id:
            rule=db.execute("""SELECT cr.*,su.dimension AS source_dimension,tu.dimension AS target_dimension
              FROM unit_conversion_rules cr JOIN measurement_units su ON su.id=cr.source_unit_id
              JOIN measurement_units tu ON tu.id=cr.target_unit_id WHERE cr.id=?""",
              (conversion_rule_id,)).fetchone()
            if not rule or rule["status"]!="approved": raise ValueError("Regra de conversão não aprovada.")
            today=db.execute("SELECT date('now')").fetchone()[0]
            if (rule["valid_from"] and rule["valid_from"]>today) or (rule["valid_until"] and rule["valid_until"]<today):
                raise ValueError("Regra de conversão fora da vigência.")
            if rule["source_unit_id"]!=row["input_unit_id"] or rule["target_unit_id"]!=target_unit:
                raise ValueError("A regra não corresponde às unidades da compatibilidade.")
            if rule["source_dimension"]!=rule["target_dimension"]:
                raise ValueError("Dimensões incompatíveis.")
            normalized=source_value*Decimal(rule["factor_decimal"])+Decimal(rule["offset_decimal"])
            rule_version=rule["version_number"]
        else:
            if target_unit!=row["input_unit_id"]:
                raise ValueError("Compatibilidade exige outra unidade; uma regra aprovada é obrigatória.")
            normalized=source_value
        db.execute("""INSERT INTO lab_result_normalizations(
          id,organization_id,lab_result_id,catalog_link_id,conversion_rule_id,
          conversion_rule_version,original_value_text,original_unit_text,
          normalized_value_decimal,normalized_unit_id,reason)
          VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
          (rid,org_id,result_id,catalog_link_id,conversion_rule_id,rule_version,
           row["original_value_text"],row["original_unit_text"],str(normalized),target_unit,reason))
        db.execute("""INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,reason,actor_user_id)
          VALUES(?,?,?,?,?,?,current_actor_id())""",(new_id(),org_id,"lab_result_normalization",rid,"proposed",reason))
    return rid


def review_lab_result_normalization(org_id, normalization_id, approved, reviewer_label, reason=None):
    reviewer=(reviewer_label or "").strip()
    if not reviewer: raise ValueError("Identifique o revisor da normalização.")
    with transaction() as db:
        row=db.execute("""SELECT n.*,lr.quality_status,r.status AS report_status,
          l.status AS link_status,l.compatibility_version AS linked_compatibility_version,
          ac.version_number AS compatibility_version,
          cr.status AS conversion_status,cr.version_number AS current_conversion_version,
          cr.valid_from AS conversion_valid_from,cr.valid_until AS conversion_valid_until,
          ts.verification_status AS conversion_source_status,
          su.dimension AS conversion_source_dimension,tu.dimension AS conversion_target_dimension,
          su.status AS conversion_source_unit_status,tu.status AS conversion_target_unit_status
          FROM lab_result_normalizations n JOIN lab_results lr ON lr.id=n.lab_result_id
          JOIN reports r ON r.id=lr.report_id
          JOIN lab_result_catalog_links l ON l.id=n.catalog_link_id
          JOIN analytical_compatibilities ac ON ac.id=l.compatibility_id
          LEFT JOIN unit_conversion_rules cr ON cr.id=n.conversion_rule_id
          LEFT JOIN technical_sources ts ON ts.id=cr.source_id
          LEFT JOIN measurement_units su ON su.id=cr.source_unit_id
          LEFT JOIN measurement_units tu ON tu.id=cr.target_unit_id
          WHERE n.id=? AND n.organization_id=? AND r.organization_id=?""",
          (normalization_id,org_id,org_id)).fetchone()
        if not row or row["status"]!="pending_review":
            raise ValueError("Normalização pendente não encontrada.")
        if approved and (row["link_status"]!="approved" or
            row["compatibility_version"]!=row["linked_compatibility_version"] or
            row["report_status"]!="accepted" or row["quality_status"] not in {"accepted","accepted_with_warning"}):
            raise ValueError("A evidência laboratorial ou associação deixou de estar válida.")
        if approved and row["conversion_rule_id"]:
            today=db.execute("SELECT date('now')").fetchone()[0]
            if (row["conversion_status"]!="approved" or
                row["current_conversion_version"]!=row["conversion_rule_version"] or
                row["conversion_source_status"]!="verified" or
                row["conversion_source_unit_status"]!="approved" or
                row["conversion_target_unit_status"]!="approved" or
                row["conversion_source_dimension"]!=row["conversion_target_dimension"] or
                (row["conversion_valid_from"] and row["conversion_valid_from"]>today) or
                (row["conversion_valid_until"] and row["conversion_valid_until"]<today)):
                raise ValueError("A regra de conversão foi alterada, perdeu aprovação ou está fora da vigência; revise a normalização.")
        status="approved" if approved else "rejected"
        db.execute("""UPDATE lab_result_normalizations SET status=?,reviewer_label=?,
          reviewed_at=CURRENT_TIMESTAMP WHERE id=? AND status='pending_review'""",
          (status,reviewer,normalization_id))
        db.execute("""INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,reason,actor_user_id)
          VALUES(?,?,?,?,?,?,current_actor_id())""",(new_id(),org_id,"lab_result_normalization",normalization_id,status,(reason or "").strip() or None))


def list_lab_result_normalizations(org_id, result_id=None):
    with transaction() as db:
        sql="""SELECT n.*,u.symbol AS normalized_unit_symbol FROM lab_result_normalizations n
          JOIN measurement_units u ON u.id=n.normalized_unit_id
          WHERE n.organization_id=?"""
        args=[org_id]
        if result_id: sql+=" AND n.lab_result_id=?"; args.append(result_id)
        return db.execute(sql+" ORDER BY n.created_at DESC",args).fetchall()
