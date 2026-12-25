"""Serviços e validações centrais do MVP."""
from uuid import uuid4
import json
from decimal import Decimal, InvalidOperation
from datetime import date, datetime
import re
from .database import transaction

def _parse_iso_date(value, label):
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        parsed=value.date()
    elif isinstance(value, date):
        parsed=value
    elif isinstance(value, str):
        try:
            parsed=date.fromisoformat(value)
        except ValueError:
            raise ValueError(f"{label} deve estar no formato AAAA-MM-DD e ser uma data válida.")
        if parsed.isoformat()!=value:
            raise ValueError(f"{label} deve estar no formato AAAA-MM-DD.")
    else:
        raise ValueError(f"{label} deve estar no formato AAAA-MM-DD.")
    return parsed.isoformat()


def _is_within_validity(valid_from, valid_until, today=None):
    start=_parse_iso_date(valid_from,"Início da vigência")
    end=_parse_iso_date(valid_until,"Fim da vigência")
    current=today or date.today()
    if isinstance(current,str):
        current=date.fromisoformat(current)
    elif isinstance(current,datetime):
        current=current.date()
    if start and date.fromisoformat(start)>current: return False
    if end and date.fromisoformat(end)<current: return False
    return True


def new_id(): return str(uuid4())

def _audit_event(db, org_id, entity_type, entity_id, action, actor_label=None, reason=None, before=None, after=None):
    db.execute(
        """INSERT INTO audit_events(
            id,organization_id,entity_type,entity_id,action,reason,actor_label,before_json,after_json
        ) VALUES(?,?,?,?,?,?,?,?,?)""",
        (new_id(),org_id,entity_type,entity_id,action,(reason or "").strip() or None,
         (actor_label or "").strip() or None,
         json.dumps(before,ensure_ascii=False,sort_keys=True) if before is not None else None,
         json.dumps(after,ensure_ascii=False,sort_keys=True) if after is not None else None),
    )

def ensure_default_organization():
    with transaction() as db:
        row=db.execute("SELECT id FROM organizations ORDER BY created_at LIMIT 1").fetchone()
        if row: return row["id"]
        oid=new_id(); db.execute("INSERT INTO organizations(id,name) VALUES(?,?)",(oid,"Organização local")); return oid

def _compatibility_validation(db, compatibility_id):
    row=db.execute("""SELECT ac.status,ac.valid_from,ac.valid_until,
        m.status AS matrix_status,p.status AS parameter_status,
        am.status AS method_status,iu.status AS input_unit_status,
        nu.status AS normalized_unit_status,
        COALESCE(ac.source_id,am.source_id) AS effective_source_id,
        ts.verification_status AS source_status
        FROM analytical_compatibilities ac
        JOIN matrices m ON m.id=ac.matrix_id
        JOIN parameters p ON p.id=ac.parameter_id
        JOIN analytical_methods am ON am.id=ac.method_id
        JOIN measurement_units iu ON iu.id=ac.input_unit_id
        LEFT JOIN measurement_units nu ON nu.id=ac.normalized_unit_id
        LEFT JOIN technical_sources ts ON ts.id=COALESCE(ac.source_id,am.source_id)
        WHERE ac.id=?""",(compatibility_id,)).fetchone()
    if not row: return False,"Compatibilidade não encontrada."
    if row["status"]!="approved": return False,"Compatibilidade não está aprovada."
    for field,label in (("matrix_status","matriz"),("parameter_status","parâmetro"),
                        ("method_status","método"),("input_unit_status","unidade de entrada")):
        if row[field]!="approved": return False,f"O item relacionado ({label}) não está aprovado."
    if row["normalized_unit_status"] is not None and row["normalized_unit_status"]!="approved":
        return False,"A unidade normalizada não está aprovada."
    if not row["effective_source_id"] or row["source_status"]!="verified":
        return False,"A fonte técnica foi revogada, não verificada ou não está vinculada."
    if not _is_within_validity(row["valid_from"],row["valid_until"]):
        return False,"A compatibilidade está fora da vigência atual do calendário local."
    return True,None


def validate_analytical_compatibility(compatibility_id):
    with transaction() as db:
        return _compatibility_validation(db,compatibility_id)


def create_property(org_id,name,municipality="",state="MT",area_ha=None):
    name=name.strip()
    if not name: raise ValueError("Informe o nome da propriedade.")
    if area_ha is not None and area_ha<=0: raise ValueError("A área deve ser maior que zero.")
    rid=new_id()
    with transaction() as db:
        db.execute("INSERT INTO properties(id,organization_id,name,municipality,state,total_area_ha) VALUES(?,?,?,?,?,?)",(rid,org_id,name,municipality.strip() or None,state.strip() or None,area_ha))
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action) VALUES(?,?,?,?,?)",(new_id(),org_id,"property",rid,"created"))
    return rid

def create_field(org_id,property_id,code,name="",area_ha=None,previous_crop="",cultivation_system=""):
    code=code.strip()
    if not code: raise ValueError("Informe o código do talhão.")
    if area_ha is not None and area_ha<=0: raise ValueError("A área deve ser maior que zero.")
    rid=new_id()
    with transaction() as db:
        if not db.execute("SELECT 1 FROM properties WHERE id=? AND organization_id=? AND status='active'",(property_id,org_id)).fetchone(): raise ValueError("Propriedade inválida para a organização ativa.")
        db.execute("INSERT INTO fields(id,organization_id,property_id,code,name,area_ha,previous_crop,cultivation_system) VALUES(?,?,?,?,?,?,?,?)",(rid,org_id,property_id,code,name.strip() or None,area_ha,previous_crop.strip() or None,cultivation_system.strip() or None))
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action) VALUES(?,?,?,?,?)",(new_id(),org_id,"field",rid,"created"))
    return rid

def create_sample(org_id,sample_code,collected_at=None,depth_top_cm=None,depth_bottom_cm=None,field_ids=None,purpose="",notes=""):
    code=sample_code.strip()
    if not code: raise ValueError("Informe a identificação da amostra.")
    collected_at=_parse_iso_date(collected_at,"Data de coleta")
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
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action) VALUES(?,?,?,?,?)",(new_id(),org_id,"sample",rid,"created"))
    return rid

def list_properties(org_id):
    with transaction() as db: return db.execute("SELECT * FROM properties WHERE organization_id=? ORDER BY name",(org_id,)).fetchall()

def _require_maintenance_actor(actor_label, reason):
    actor=(actor_label or "").strip()
    why=(reason or "").strip()
    if not actor: raise ValueError("Identifique o responsável pela alteração.")
    if not why: raise ValueError("Informe o motivo da alteração.")
    return actor,why


def update_property(org_id, property_id, name, municipality="", state="MT",
                    area_ha=None, actor_label=None, reason=None):
    actor,why=_require_maintenance_actor(actor_label,reason)
    name=(name or "").strip()
    if not name: raise ValueError("Informe o nome da propriedade.")
    if area_ha is not None and area_ha<=0: raise ValueError("A área deve ser maior que zero.")
    with transaction() as db:
        row=db.execute("SELECT * FROM properties WHERE id=? AND organization_id=? AND status='active'",
                       (property_id,org_id)).fetchone()
        if not row: raise ValueError("Propriedade ativa não encontrada.")
        before=dict(row)
        db.execute("""UPDATE properties SET name=?,municipality=?,state=?,total_area_ha=?
                      WHERE id=? AND organization_id=?""",
                   (name,municipality.strip() or None,state.strip() or None,area_ha,property_id,org_id))
        after={**before,"name":name,"municipality":municipality.strip() or None,
               "state":state.strip() or None,"total_area_ha":area_ha}
        _audit_event(db,org_id,"property",property_id,"updated",actor,why,before,after)


def archive_property(org_id, property_id, actor_label, reason):
    actor,why=_require_maintenance_actor(actor_label,reason)
    with transaction() as db:
        row=db.execute("SELECT * FROM properties WHERE id=? AND organization_id=? AND status='active'",
                       (property_id,org_id)).fetchone()
        if not row: raise ValueError("Propriedade ativa não encontrada.")
        if db.execute("SELECT 1 FROM fields WHERE property_id=? AND status='active' LIMIT 1",
                      (property_id,)).fetchone():
            raise ValueError("Arquive ou transfira os talhões ativos antes de arquivar a propriedade.")
        before=dict(row)
        db.execute("UPDATE properties SET status='archived' WHERE id=? AND organization_id=?",
                   (property_id,org_id))
        _audit_event(db,org_id,"property",property_id,"archived",actor,why,before,
                     {**before,"status":"archived"})


def update_field(org_id, field_id, code, name="", area_ha=None,
                 previous_crop="", cultivation_system="", actor_label=None, reason=None):
    actor,why=_require_maintenance_actor(actor_label,reason)
    code=(code or "").strip()
    if not code: raise ValueError("Informe o código do talhão.")
    if area_ha is not None and area_ha<=0: raise ValueError("A área deve ser maior que zero.")
    with transaction() as db:
        row=db.execute("SELECT * FROM fields WHERE id=? AND organization_id=? AND status='active'",
                       (field_id,org_id)).fetchone()
        if not row: raise ValueError("Talhão ativo não encontrado.")
        if not db.execute("SELECT 1 FROM properties WHERE id=? AND organization_id=? AND status='active'",
                          (row["property_id"],org_id)).fetchone():
            raise ValueError("A propriedade do talhão não está ativa.")
        before=dict(row)
        db.execute("""UPDATE fields SET code=?,name=?,area_ha=?,previous_crop=?,cultivation_system=?
                      WHERE id=? AND organization_id=?""",
                   (code,name.strip() or None,area_ha,previous_crop.strip() or None,
                    cultivation_system.strip() or None,field_id,org_id))
        after={**before,"code":code,"name":name.strip() or None,"area_ha":area_ha,
               "previous_crop":previous_crop.strip() or None,
               "cultivation_system":cultivation_system.strip() or None}
        _audit_event(db,org_id,"field",field_id,"updated",actor,why,before,after)


def archive_field(org_id, field_id, actor_label, reason):
    actor,why=_require_maintenance_actor(actor_label,reason)
    with transaction() as db:
        row=db.execute("SELECT * FROM fields WHERE id=? AND organization_id=? AND status='active'",
                       (field_id,org_id)).fetchone()
        if not row: raise ValueError("Talhão ativo não encontrado.")
        before=dict(row)
        db.execute("UPDATE fields SET status='archived' WHERE id=? AND organization_id=?",
                   (field_id,org_id))
        _audit_event(db,org_id,"field",field_id,"archived",actor,why,before,
                     {**before,"status":"archived"})


def update_sample(org_id, sample_id, sample_code, collected_at=None,
                  depth_top_cm=None, depth_bottom_cm=None, purpose="", notes="",
                  actor_label=None, reason=None):
    actor,why=_require_maintenance_actor(actor_label,reason)
    code=(sample_code or "").strip()
    if not code: raise ValueError("Informe a identificação da amostra.")
    collected_at=_parse_iso_date(collected_at,"Data de coleta")
    if (depth_top_cm is None)!=(depth_bottom_cm is None):
        raise ValueError("Informe as duas profundidades ou deixe ambas sem informação.")
    if depth_top_cm is not None and depth_bottom_cm<=depth_top_cm:
        raise ValueError("A profundidade final deve ser maior que a inicial.")
    with transaction() as db:
        row=db.execute("SELECT * FROM samples WHERE id=? AND organization_id=? AND status='active'",
                       (sample_id,org_id)).fetchone()
        if not row: raise ValueError("Amostra ativa não encontrada.")
        before=dict(row)
        db.execute("""UPDATE samples SET sample_code=?,collected_at=?,depth_top_cm=?,
                      depth_bottom_cm=?,purpose=?,notes=? WHERE id=? AND organization_id=?""",
                   (code,collected_at,depth_top_cm,depth_bottom_cm,purpose or None,notes or None,
                    sample_id,org_id))
        after={**before,"sample_code":code,"collected_at":collected_at,
               "depth_top_cm":depth_top_cm,"depth_bottom_cm":depth_bottom_cm,
               "purpose":purpose or None,"notes":notes or None}
        _audit_event(db,org_id,"sample",sample_id,"updated",actor,why,before,after)


def archive_sample(org_id, sample_id, actor_label, reason):
    actor,why=_require_maintenance_actor(actor_label,reason)
    with transaction() as db:
        row=db.execute("SELECT * FROM samples WHERE id=? AND organization_id=? AND status='active'",
                       (sample_id,org_id)).fetchone()
        if not row: raise ValueError("Amostra ativa não encontrada.")
        before=dict(row)
        db.execute("UPDATE samples SET status='archived' WHERE id=? AND organization_id=?",
                   (sample_id,org_id))
        _audit_event(db,org_id,"sample",sample_id,"archived",actor,why,before,
                     {**before,"status":"archived"})


def update_laboratory(org_id, laboratory_id, name, actor_label=None, reason=None):
    actor,why=_require_maintenance_actor(actor_label,reason)
    name=(name or "").strip()
    if not name: raise ValueError("Informe o nome do laboratório.")
    with transaction() as db:
        row=db.execute("SELECT * FROM laboratories WHERE id=? AND organization_id=? AND status='active'",
                       (laboratory_id,org_id)).fetchone()
        if not row: raise ValueError("Laboratório ativo não encontrado.")
        before=dict(row)
        db.execute("UPDATE laboratories SET name=? WHERE id=? AND organization_id=?",
                   (name,laboratory_id,org_id))
        _audit_event(db,org_id,"laboratory",laboratory_id,"updated",actor,why,before,
                     {**before,"name":name})


def archive_laboratory(org_id, laboratory_id, actor_label, reason):
    actor,why=_require_maintenance_actor(actor_label,reason)
    with transaction() as db:
        row=db.execute("SELECT * FROM laboratories WHERE id=? AND organization_id=? AND status='active'",
                       (laboratory_id,org_id)).fetchone()
        if not row: raise ValueError("Laboratório ativo não encontrado.")
        before=dict(row)
        db.execute("UPDATE laboratories SET status='archived' WHERE id=? AND organization_id=?",
                   (laboratory_id,org_id))
        _audit_event(db,org_id,"laboratory",laboratory_id,"archived",actor,why,before,
                     {**before,"status":"archived"})

def list_fields(org_id):
    with transaction() as db: return db.execute("SELECT f.*,p.name AS property_name FROM fields f JOIN properties p ON p.id=f.property_id WHERE f.organization_id=? ORDER BY p.name,f.code",(org_id,)).fetchall()
def list_samples(org_id):
    with transaction() as db: return db.execute("SELECT s.*,GROUP_CONCAT(f.code,', ') AS field_codes FROM samples s LEFT JOIN sample_territory_links l ON l.sample_id=s.id LEFT JOIN fields f ON f.id=l.field_id WHERE s.organization_id=? GROUP BY s.id ORDER BY s.created_at DESC",(org_id,)).fetchall()
def active_properties(org_id):
    with transaction() as db: return db.execute("SELECT id,name FROM properties WHERE organization_id=? AND status='active' ORDER BY name",(org_id,)).fetchall()
def active_fields(org_id):
    with transaction() as db:
        return db.execute("""SELECT f.id,f.code,f.name,p.name AS property_name
            FROM fields f JOIN properties p ON p.id=f.property_id
            WHERE f.organization_id=? AND f.status='active' AND p.status='active'
            ORDER BY p.name,f.code,f.id""",(org_id,)).fetchall()


def field_option_label(field):
    property_name=(field["property_name"] or "Propriedade sem nome").strip()
    field_name=(field["name"] or "").strip()
    suffix=f" — {field_name}" if field_name else ""
    return f"{property_name} · {field['code']}{suffix} [{field['id'][:8]}]"


# Fluxo laboratorial manual. Os valores são preservados literalmente.
def create_laboratory(org_id, name):
    name=(name or "").strip()
    if not name: raise ValueError("Informe o nome do laboratório.")
    rid=new_id()
    with transaction() as db:
        db.execute("INSERT INTO laboratories(id,organization_id,name) VALUES(?,?,?)",(rid,org_id,name))
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action) VALUES(?,?,?,?,?)",(new_id(),org_id,"laboratory",rid,"created"))
    return rid

def list_laboratories(org_id):
    with transaction() as db:
        return db.execute(
            "SELECT * FROM laboratories WHERE organization_id=? AND status='active' ORDER BY name,id",
            (org_id,),
        ).fetchall()

def list_all_laboratories(org_id):
    with transaction() as db:
        return db.execute(
            "SELECT * FROM laboratories WHERE organization_id=? ORDER BY name,id",
            (org_id,),
        ).fetchall()


def create_report(org_id, report_code, laboratory_id=None, issued_at=None, document_filename=None, document_sha256=None, document_mime_type=None, notes=""):
    code=(report_code or "").strip()
    if not code: raise ValueError("Informe a identificação do laudo.")
    issued_at=_parse_iso_date(issued_at,"Data de emissão")
    if document_sha256 and (len(document_sha256)!=64 or any(c not in "0123456789abcdefABCDEF" for c in document_sha256)):
        raise ValueError("O SHA-256 deve conter exatamente 64 caracteres hexadecimais.")
    rid=new_id()
    with transaction() as db:
        if laboratory_id and not db.execute("SELECT 1 FROM laboratories WHERE id=? AND organization_id=? AND status='active'",(laboratory_id,org_id)).fetchone():
            raise ValueError("Laboratório inválido para a organização ativa.")
        db.execute("""INSERT INTO reports(id,organization_id,laboratory_id,report_code,issued_at,document_filename,document_sha256,document_mime_type,notes)
                      VALUES(?,?,?,?,?,?,?,?,?)""",(rid,org_id,laboratory_id,code,issued_at,document_filename,document_sha256.lower() if document_sha256 else None,document_mime_type,notes or None))
        db.execute("INSERT INTO report_revisions(id,report_id,organization_id,version_number,revision_kind,reason) VALUES(?,?,?,1,'original','Registro inicial do laudo.')",(new_id(),rid,org_id))
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action) VALUES(?,?,?,?,?)",(new_id(),org_id,"report",rid,"created"))
    return rid

def link_report_sample(org_id, report_id, sample_id, laboratory_sample_label):
    label=(laboratory_sample_label or "").strip()
    if not label: raise ValueError("Informe o código da amostra conforme aparece no laudo.")
    with transaction() as db:
        if not db.execute("SELECT 1 FROM reports WHERE id=? AND organization_id=? AND status='pending_review'",(report_id,org_id)).fetchone():
            raise ValueError("Laudo inexistente, de outra organização ou já encerrado.")
        if not db.execute("SELECT 1 FROM samples WHERE id=? AND organization_id=? AND status='active'",(sample_id,org_id)).fetchone():
            raise ValueError("Amostra interna inválida para a organização ativa.")
        duplicate=db.execute(
            """SELECT 1 FROM report_samples
               WHERE report_id=? AND sample_id<>?
               AND lower(trim(laboratory_sample_label))=lower(trim(?))""",
            (report_id,sample_id,label),
        ).fetchone()
        if duplicate: raise ValueError("Este código de amostra do laboratório já está vinculado a outra amostra neste laudo.")
        revision=db.execute("SELECT id FROM report_revisions WHERE report_id=? AND is_current=1",(report_id,)).fetchone()
        if not revision: raise ValueError("A versão vigente do laudo não foi encontrada.")
        db.execute("INSERT INTO report_samples(report_id,sample_id,laboratory_sample_label,link_status,report_revision_id) VALUES(?,?,?,'pending',?)",(report_id,sample_id,label,revision["id"]))
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action) VALUES(?,?,?,?,?)",(new_id(),org_id,"report_sample",report_id,"sample_linked"))

def add_lab_result(org_id, report_id, sample_id, original_parameter_label, original_value_text, original_unit_text=None, notes=""):
    parameter=(original_parameter_label or "").strip(); value=(original_value_text or "").strip()
    if not parameter or not value: raise ValueError("Informe o parâmetro e o valor exatamente como apresentados no laudo.")
    rid=new_id()
    with transaction() as db:
        report=db.execute("SELECT status FROM reports WHERE id=? AND organization_id=?",(report_id,org_id)).fetchone()
        if not report or report["status"]!="pending_review": raise ValueError("Somente laudos em conferência podem receber resultados.")
        link=db.execute("SELECT link_status,report_revision_id FROM report_samples WHERE report_id=? AND sample_id=?",(report_id,sample_id)).fetchone()
        if not link or link["link_status"]!="confirmed": raise ValueError("Confirme o vínculo entre a amostra interna e o laudo antes de registrar resultados.")
        revision=db.execute("SELECT id FROM report_revisions WHERE report_id=? AND is_current=1",(report_id,)).fetchone()
        if not revision: raise ValueError("La versão vigente do laudo não foi encontrada.")
        if link["report_revision_id"] != revision["id"]:
            raise ValueError("O vínculo da amostra pertence a uma versão substituída do laudo.")
        db.execute("""INSERT INTO lab_results(id,report_id,sample_id,original_parameter_label,original_value_text,original_unit_text,notes,report_revision_id)
                      VALUES(?,?,?,?,?,?,?,?)""",(rid,report_id,sample_id,parameter,value,(original_unit_text or "").strip() or None,notes or None,revision["id"]))
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action) VALUES(?,?,?,?,?)",(new_id(),org_id,"lab_result",rid,"transcribed"))
    return rid

def review_report_sample(org_id, report_id, sample_id, accepted, reviewer_label):
    reviewer=(reviewer_label or "").strip()
    if not reviewer: raise ValueError("Identifique o responsável pela conferência do vínculo.")
    status="confirmed" if accepted else "rejected"
    with transaction() as db:
        report=db.execute("SELECT status FROM reports WHERE id=? AND organization_id=?",(report_id,org_id)).fetchone()
        if not report or report["status"]!="pending_review": raise ValueError("Laudo não está disponível para conferência.")
        link=db.execute("SELECT link_status FROM report_samples WHERE report_id=? AND sample_id=?",(report_id,sample_id)).fetchone()
        if not link: raise ValueError("Vínculo laudo-amostra não encontrado.")
        before={"link_status":link["link_status"]}
        db.execute("UPDATE report_samples SET link_status=? WHERE report_id=? AND sample_id=?",(status,report_id,sample_id))
        _audit_event(db,org_id,"report_sample",report_id,"link_"+status,reviewer,
                     "Conferência do vínculo",before,{"link_status":status})

def review_lab_result(org_id, result_id, quality_status, notes="", reviewer_label=None):
    reviewer=(reviewer_label or "").strip()
    if not reviewer: raise ValueError("Identifique o responsável pela conferência do resultado.")
    allowed={"accepted","accepted_with_warning","restricted","rejected_for_use"}
    if quality_status not in allowed: raise ValueError("Estado de conferência inválido.")
    with transaction() as db:
        row=db.execute("""SELECT lr.quality_status,lr.notes,lr.original_parameter_label,
                          lr.original_value_text,lr.original_unit_text,lr.record_status,
                          lr.report_revision_id,r.id AS report_id
                          FROM lab_results lr JOIN reports r ON r.id=lr.report_id
                          JOIN report_samples rs ON rs.report_id=lr.report_id AND rs.sample_id=lr.sample_id
                          WHERE lr.id=? AND r.organization_id=? AND r.status='pending_review'
                          AND rs.link_status='confirmed' AND lr.record_status='active'""",
                       (result_id,org_id)).fetchone()
        if not row: raise ValueError("Resultado não encontrado, vínculo não confirmado ou laudo já encerrado.")
        before=dict(row)
        new_notes=notes.strip() or row["notes"]
        db.execute("UPDATE lab_results SET quality_status=?,notes=? WHERE id=?",
                   (quality_status,new_notes,result_id))
        after={**before,"quality_status":quality_status,"notes":new_notes}
        _audit_event(db,org_id,"lab_result",result_id,"reviewed",reviewer,
                     notes.strip() or "Conferência do resultado",before,after)

def close_report_review(org_id, report_id, accepted, review_notes="", reviewer_label=None):
    reviewer=(reviewer_label or "").strip()
    if not reviewer: raise ValueError("Identifique o responsável pelo encerramento do laudo.")
    with transaction() as db:
        report=db.execute("SELECT status,review_notes FROM reports WHERE id=? AND organization_id=?",(report_id,org_id)).fetchone()
        if not report or report["status"]!="pending_review": raise ValueError("Laudo não está pendente de conferência.")
        pending_links=db.execute("SELECT COUNT(*) FROM report_samples WHERE report_id=? AND link_status='pending'",(report_id,)).fetchone()[0]
        pending_results=db.execute("SELECT COUNT(*) FROM lab_results WHERE report_id=? AND record_status='active' AND quality_status='unreviewed'",(report_id,)).fetchone()[0]
        if pending_links or pending_results: raise ValueError("Conclua a conferência de todos os vínculos e resultados antes de encerrar o laudo.")
        if accepted and not db.execute("SELECT 1 FROM report_samples WHERE report_id=? AND link_status='confirmed' LIMIT 1",(report_id,)).fetchone():
            raise ValueError("Um laudo aceito precisa ter ao menos uma amostra confirmada.")
        if accepted and not db.execute(
            """SELECT 1 FROM lab_results
               WHERE report_id=? AND record_status='active'
               AND quality_status IN ('accepted','accepted_with_warning') LIMIT 1""",
            (report_id,),
        ).fetchone():
            raise ValueError("Um laudo aceito precisa conter ao menos um resultado ativo conferido como aceito.")
        if accepted and db.execute(
            """SELECT 1 FROM report_samples rs
               WHERE rs.report_id=? AND rs.link_status='confirmed'
               AND NOT EXISTS (
                 SELECT 1 FROM lab_results lr
                 WHERE lr.report_id=rs.report_id AND lr.sample_id=rs.sample_id
                   AND lr.record_status='active'
                   AND lr.quality_status IN ('accepted','accepted_with_warning')
               )
               LIMIT 1""",
            (report_id,),
        ).fetchone():
            raise ValueError("Cada amostra confirmada precisa ter ao menos um resultado ativo conferido como aceito.")
        status="accepted" if accepted else "rejected"
        db.execute("UPDATE reports SET status=?,reviewed_at=CURRENT_TIMESTAMP,review_notes=? WHERE id=?",
                   (status,review_notes.strip() or None,report_id))
        _audit_event(db,org_id,"report",report_id,status,reviewer,review_notes,
                     {"status":report["status"],"review_notes":report["review_notes"]},
                     {"status":status,"review_notes":review_notes.strip() or None})

def reopen_report_review(org_id, report_id, responsible_label, reason):
    """Reabre laudo encerrado com identificação e justificativa auditáveis."""
    responsible=(responsible_label or "").strip()
    reason=(reason or "").strip()
    if not responsible: raise ValueError("Informe o nome do responsável pela reabertura.")
    if not reason: raise ValueError("Informe o motivo da reabertura.")
    with transaction() as db:
        report=db.execute(
            "SELECT status,reviewed_at,review_notes FROM reports WHERE id=? AND organization_id=?",
            (report_id,org_id),
        ).fetchone()
        if not report: raise ValueError("Laudo não encontrado nesta organização.")
        if report["status"] not in {"accepted","rejected"}:
            raise ValueError("Somente um laudo encerrado pode ser reaberto.")
        # Derivados aprovados ou pendentes deixam de ser utilizáveis quando o laudo
        # volta à conferência. O histórico é preservado com estado substituído.
        derived_links = db.execute(
            """SELECT l.id,l.status FROM lab_result_catalog_links l
               JOIN lab_results lr ON lr.id=l.lab_result_id
               WHERE lr.report_id=? AND l.status IN ('pending_review','approved')""",
            (report_id,),
        ).fetchall()
        derived_normalizations = db.execute(
            """SELECT n.id,n.status FROM lab_result_normalizations n
               JOIN lab_results lr ON lr.id=n.lab_result_id
               WHERE lr.report_id=? AND n.status IN ('pending_review','approved')""",
            (report_id,),
        ).fetchall()
        for item in derived_links:
            db.execute(
                "UPDATE lab_result_catalog_links SET status='superseded' WHERE id=?",
                (item["id"],),
            )
            _audit_event(
                db,org_id,"lab_result_catalog_link",item["id"],
                "superseded_on_report_reopen",responsible,reason,
                {"status":item["status"]},{"status":"superseded"},
            )
        for item in derived_normalizations:
            db.execute(
                "UPDATE lab_result_normalizations SET status='superseded' WHERE id=?",
                (item["id"],),
            )
            _audit_event(
                db,org_id,"lab_result_normalization",item["id"],
                "superseded_on_report_reopen",responsible,reason,
                {"status":item["status"]},{"status":"superseded"},
            )
        db.execute(
            "UPDATE reports SET status='pending_review',reviewed_at=NULL WHERE id=? AND organization_id=?",
            (report_id,org_id),
        )
        _audit_event(db,org_id,"report",report_id,"reopened",responsible,reason,
                     dict(report),{"status":"pending_review","reviewed_at":None,"review_notes":report["review_notes"]})

def reopen_report_sample_link(org_id, report_id, sample_id, responsible_label, reason):
    """Retorna vínculo rejeitado ao estado pendente sem apagar a rejeição auditada."""
    responsible=(responsible_label or "").strip()
    reason=(reason or "").strip()
    if not responsible: raise ValueError("Informe o nome do responsável pela correção do vínculo.")
    if not reason: raise ValueError("Informe o motivo da correção do vínculo.")
    with transaction() as db:
        report=db.execute(
            "SELECT status FROM reports WHERE id=? AND organization_id=?",
            (report_id,org_id),
        ).fetchone()
        if not report or report["status"]!="pending_review":
            raise ValueError("Reabra o laudo antes de corrigir um vínculo.")
        link=db.execute(
            """SELECT rs.link_status FROM report_samples rs
               JOIN reports r ON r.id=rs.report_id
               JOIN samples s ON s.id=rs.sample_id
               WHERE rs.report_id=? AND rs.sample_id=? AND r.organization_id=? AND s.organization_id=?""",
            (report_id,sample_id,org_id,org_id),
        ).fetchone()
        if not link or link["link_status"]!="rejected":
            raise ValueError("Somente um vínculo rejeitado pode ser reaberto.")
        before={"link_status":link["link_status"]}
        db.execute(
            "UPDATE report_samples SET link_status='pending' WHERE report_id=? AND sample_id=?",
            (report_id,sample_id),
        )
        _audit_event(db,org_id,"report_sample",report_id,"reopened",responsible,reason,
                     before,{"link_status":"pending","sample_id":sample_id})

def review_lab_result_catalog_link(org_id, link_id, approved, reviewer_label, reason=None):
    reviewer=(reviewer_label or "").strip()
    if not reviewer: raise ValueError("Identifique o revisor responsável pela associação.")
    with transaction() as db:
        link=db.execute("""SELECT l.*,lr.quality_status,lr.record_status,r.status AS report_status,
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
            if link["record_status"]!="active" or link["report_status"]!="accepted" or link["quality_status"] not in {"accepted","accepted_with_warning"}:
                raise ValueError("O resultado deixou de atender aos critérios de aceitação laboratorial.")
            if link["compatibility_status"]!="approved" or link["current_compatibility_version"]!=link["compatibility_version"]:
                raise ValueError("A compatibilidade foi alterada ou deixou de estar aprovada; revise a proposta.")
            valid,validation_error=_compatibility_validation(db,link["compatibility_id"])
            if not valid: raise ValueError(validation_error or "A compatibilidade perdeu validade.")
        db.execute("""UPDATE lab_result_catalog_links SET status=?,reviewer_label=?,
            reviewed_at=CURRENT_TIMESTAMP WHERE id=? AND status='pending_review'""",
            (status,reviewer,link_id))
        _audit_event(db,org_id,"lab_result_catalog_link",link_id,status,reviewer,reason,
                     {"status":link["status"],"reviewer_label":link["reviewer_label"]},
                     {"status":status,"reviewer_label":reviewer})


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
def create_unit_conversion_rule(parameter_id, source_unit_id, target_unit_id, factor_decimal,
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
    valid_from=_parse_iso_date(valid_from,"Início da vigência")
    valid_until=_parse_iso_date(valid_until,"Fim da vigência")
    if valid_from and valid_until and date.fromisoformat(valid_until)<date.fromisoformat(valid_from):
        raise ValueError("A vigência final não pode anteceder a inicial.")
    rid=new_id()
    with transaction() as db:
        source=db.execute("SELECT verification_status FROM technical_sources WHERE id=?",(source_id,)).fetchone()
        parameter=db.execute("SELECT dimension,status FROM parameters WHERE id=?",(parameter_id,)).fetchone()
        a=db.execute("SELECT dimension,status FROM measurement_units WHERE id=?",(source_unit_id,)).fetchone()
        b=db.execute("SELECT dimension,status FROM measurement_units WHERE id=?",(target_unit_id,)).fetchone()
        if not source or not parameter or not a or not b: raise ValueError("Fonte, parâmetro e unidades devem existir.")
        if source["verification_status"]!="verified": raise ValueError("A fonte da regra precisa estar verificada.")
        if parameter["status"]!="approved": raise ValueError("O parâmetro precisa estar aprovado.")
        if a["status"]!="approved" or b["status"]!="approved": raise ValueError("As unidades precisam estar aprovadas.")
        dimension=parameter["dimension"]
        if dimension not in VALID_DIMENSIONS or a["dimension"]!=dimension or b["dimension"]!=dimension:
            raise ValueError("As duas unidades precisam ter a mesma dimensão controlada do parâmetro.")
        db.execute("""INSERT INTO unit_conversion_rules(
          id,source_unit_id,target_unit_id,factor_decimal,offset_decimal,source_id,
          version_number,valid_from,valid_until,reason,parameter_id)
          VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
          (rid,source_unit_id,target_unit_id,str(factor),str(offset),source_id,
           int(version_number),valid_from,valid_until,reason,parameter_id))
    return rid


def review_unit_conversion_rule(rule_id, approved, reviewer_label, reason):
    reviewer=(reviewer_label or "").strip()
    reason=(reason or "").strip()
    if not reviewer: raise ValueError("Identifique o revisor da regra.")
    if not reason: raise ValueError("Informe o motivo da decisão.")
    audit_org=ensure_default_organization()
    with transaction() as db:
        row=db.execute("""SELECT cr.*,su.dimension AS source_dimension,tu.dimension AS target_dimension,
          su.status AS source_unit_status,tu.status AS target_unit_status,
          p.dimension AS parameter_dimension,p.status AS parameter_status,
          ts.verification_status FROM unit_conversion_rules cr
          JOIN measurement_units su ON su.id=cr.source_unit_id
          JOIN measurement_units tu ON tu.id=cr.target_unit_id
          JOIN parameters p ON p.id=cr.parameter_id
          JOIN technical_sources ts ON ts.id=cr.source_id WHERE cr.id=?""",(rule_id,)).fetchone()
        if not row: raise ValueError("Regra de conversão não encontrada.")
        if row["status"]!="draft":
            raise ValueError("A regra já foi revisada; crie uma nova versão em vez de sobrescrevê-la.")
        if approved and (row["verification_status"]!="verified" or
                         row["parameter_status"]!="approved" or
                         row["source_unit_status"]!="approved" or row["target_unit_status"]!="approved" or
                         row["parameter_dimension"] not in VALID_DIMENSIONS or
                         row["source_dimension"]!=row["parameter_dimension"] or
                         row["target_dimension"]!=row["parameter_dimension"]):
            raise ValueError("Aprovação exige fonte verificada, parâmetro e unidades aprovados e dimensões correspondentes.")
        if approved and not _is_within_validity(row["valid_from"],row["valid_until"]):
            raise ValueError("A regra não está vigente no calendário local.")
        status="approved" if approved else "rejected"
        db.execute("""UPDATE unit_conversion_rules SET status=?,reviewer_label=?,
          reviewed_at=CURRENT_TIMESTAMP WHERE id=? AND status='draft'""",
          (status,reviewer,rule_id))
        _audit_event(db,audit_org,"unit_conversion_rule",rule_id,
                     "review_"+status,reviewer,reason,
                     {"status":row["status"]},{"status":status,"parameter_id":row["parameter_id"]})


def create_lab_result_normalization(org_id, result_id, catalog_link_id,
                                    reason, conversion_rule_id=None):
    reason=(reason or "").strip()
    if not reason: raise ValueError("Informe a justificativa da normalização.")
    rid=new_id()
    with transaction() as db:
        row=db.execute("""SELECT lr.original_value_text,lr.original_unit_text,lr.record_status,lr.quality_status,
          r.status AS report_status,l.status AS link_status,l.compatibility_version,
          ac.id AS compatibility_id,ac.parameter_id AS compatibility_parameter_id,ac.version_number,
          ac.input_unit_id,ac.normalized_unit_id,iu.symbol AS input_symbol
          FROM lab_results lr JOIN reports r ON r.id=lr.report_id
          JOIN lab_result_catalog_links l ON l.lab_result_id=lr.id
          JOIN analytical_compatibilities ac ON ac.id=l.compatibility_id
          JOIN measurement_units iu ON iu.id=ac.input_unit_id
          WHERE lr.id=? AND l.id=? AND l.organization_id=? AND r.organization_id=?""",
          (result_id,catalog_link_id,org_id,org_id)).fetchone()
        if not row or row["record_status"]!="active" or row["report_status"]!="accepted" or row["quality_status"] not in {"accepted","accepted_with_warning"} or row["link_status"]!="approved" or row["version_number"]!=row["compatibility_version"]:
            raise ValueError("A normalização exige resultado aceito, associação aprovada e versão vigente.")
        valid,validation_error=_compatibility_validation(db,row["compatibility_id"])
        if not valid: raise ValueError(validation_error or "A compatibilidade perdeu validade.")
        source_value=_parse_decimal_result(row["original_value_text"])
        target_unit=row["normalized_unit_id"] or row["input_unit_id"]
        rule_version=None
        if conversion_rule_id:
            rule=db.execute("""SELECT cr.*,su.dimension AS source_dimension,tu.dimension AS target_dimension,
              su.status AS source_unit_status,tu.status AS target_unit_status,
              p.dimension AS parameter_dimension,p.status AS parameter_status,
              ts.verification_status AS conversion_source_status
              FROM unit_conversion_rules cr JOIN measurement_units su ON su.id=cr.source_unit_id
              JOIN measurement_units tu ON tu.id=cr.target_unit_id
              JOIN parameters p ON p.id=cr.parameter_id
              JOIN technical_sources ts ON ts.id=cr.source_id WHERE cr.id=?""",
              (conversion_rule_id,)).fetchone()
            if not rule or rule["status"]!="approved" or rule["conversion_source_status"]!="verified": raise ValueError("Regra de conversão não aprovada ou fonte revogada.")
            if not _is_within_validity(rule["valid_from"],rule["valid_until"]):
                raise ValueError("Regra de conversão fora da vigência no calendário local.")
            if rule["source_unit_id"]!=row["input_unit_id"] or rule["target_unit_id"]!=target_unit:
                raise ValueError("A regra não corresponde às unidades da compatibilidade.")
            if rule["parameter_id"]!=row["compatibility_parameter_id"]:
                raise ValueError("A regra de conversão pertence a outro parâmetro analítico.")
            if (rule["parameter_status"]!="approved" or rule["source_unit_status"]!="approved" or
                rule["target_unit_status"]!="approved" or rule["parameter_dimension"] not in VALID_DIMENSIONS or
                rule["source_dimension"]!=rule["parameter_dimension"] or
                rule["target_dimension"]!=rule["parameter_dimension"]):
                raise ValueError("Parâmetro ou unidades perderam aprovação ou possuem dimensão incompatível.")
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
        db.execute("""INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,reason)
          VALUES(?,?,?,?,?,?)""",(new_id(),org_id,"lab_result_normalization",rid,"proposed",reason))
    return rid


def review_lab_result_normalization(org_id, normalization_id, approved, reviewer_label, reason=None):
    reviewer=(reviewer_label or "").strip()
    if not reviewer: raise ValueError("Identifique o revisor da normalização.")
    with transaction() as db:
        row=db.execute("""SELECT n.*,lr.quality_status,lr.record_status,r.status AS report_status,
          l.status AS link_status,l.compatibility_version AS linked_compatibility_version,
          ac.id AS compatibility_id,ac.parameter_id AS compatibility_parameter_id,ac.version_number AS compatibility_version,
          cr.status AS conversion_status,cr.version_number AS current_conversion_version,
          cr.valid_from AS conversion_valid_from,cr.valid_until AS conversion_valid_until,
          cr.parameter_id AS conversion_parameter_id,cp.status AS conversion_parameter_status,
          cp.dimension AS conversion_parameter_dimension,
          ts.verification_status AS conversion_source_status,
          su.dimension AS conversion_source_dimension,tu.dimension AS conversion_target_dimension,
          su.status AS conversion_source_unit_status,tu.status AS conversion_target_unit_status
          FROM lab_result_normalizations n JOIN lab_results lr ON lr.id=n.lab_result_id
          JOIN reports r ON r.id=lr.report_id
          JOIN lab_result_catalog_links l ON l.id=n.catalog_link_id
          JOIN analytical_compatibilities ac ON ac.id=l.compatibility_id
          LEFT JOIN unit_conversion_rules cr ON cr.id=n.conversion_rule_id
          LEFT JOIN parameters cp ON cp.id=cr.parameter_id
          LEFT JOIN technical_sources ts ON ts.id=cr.source_id
          LEFT JOIN measurement_units su ON su.id=cr.source_unit_id
          LEFT JOIN measurement_units tu ON tu.id=cr.target_unit_id
          WHERE n.id=? AND n.organization_id=? AND r.organization_id=?""",
          (normalization_id,org_id,org_id)).fetchone()
        if not row or row["status"]!="pending_review":
            raise ValueError("Normalização pendente não encontrada.")
        if approved and (row["record_status"]!="active" or row["link_status"]!="approved" or
            row["compatibility_version"]!=row["linked_compatibility_version"] or
            row["report_status"]!="accepted" or row["quality_status"] not in {"accepted","accepted_with_warning"}):
            raise ValueError("A evidência laboratorial ou associação deixou de estar válida.")
        if approved:
            valid,validation_error=_compatibility_validation(db,row["compatibility_id"])
            if not valid: raise ValueError(validation_error or "A compatibilidade perdeu validade.")
        if approved and row["conversion_rule_id"]:
            if (row["conversion_status"]!="approved" or
                row["current_conversion_version"]!=row["conversion_rule_version"] or
                row["conversion_source_status"]!="verified" or
                row["conversion_parameter_id"]!=row["compatibility_parameter_id"] or
                row["conversion_parameter_status"]!="approved" or
                row["conversion_source_unit_status"]!="approved" or
                row["conversion_target_unit_status"]!="approved" or
                row["conversion_parameter_dimension"] not in VALID_DIMENSIONS or
                row["conversion_source_dimension"]!=row["conversion_parameter_dimension"] or
                row["conversion_target_dimension"]!=row["conversion_parameter_dimension"] or
                not _is_within_validity(row["conversion_valid_from"],row["conversion_valid_until"])):
                raise ValueError("A regra de conversão foi alterada, perdeu aprovação ou está fora da vigência no calendário local; revise a normalização.")
        status="approved" if approved else "rejected"
        db.execute("""UPDATE lab_result_normalizations SET status=?,reviewer_label=?,
          reviewed_at=CURRENT_TIMESTAMP WHERE id=? AND status='pending_review'""",
          (status,reviewer,normalization_id))
        _audit_event(db,org_id,"lab_result_normalization",normalization_id,status,reviewer,reason,
                     {"status":row["status"],"normalized_value":row["normalized_value_decimal"]},
                     {"status":status,"normalized_value":row["normalized_value_decimal"]})


def list_lab_result_normalizations(org_id, result_id=None):
    with transaction() as db:
        sql="""SELECT n.*,u.symbol AS normalized_unit_symbol FROM lab_result_normalizations n
          JOIN measurement_units u ON u.id=n.normalized_unit_id
          WHERE n.organization_id=?"""
        args=[org_id]
        if result_id: sql+=" AND n.lab_result_id=?"; args.append(result_id)
        return db.execute(sql+" ORDER BY n.created_at DESC",args).fetchall()


# Funções de consulta e catálogo preservadas durante a revisão de auditoria.

def list_reports(org_id):
    with transaction() as db:
        return db.execute("""SELECT r.*,l.name AS laboratory_name,COUNT(DISTINCT rs.sample_id) AS linked_samples,COUNT(DISTINCT lr.id) AS result_count
                             FROM reports r LEFT JOIN laboratories l ON l.id=r.laboratory_id
                             LEFT JOIN report_samples rs ON rs.report_id=r.id LEFT JOIN lab_results lr ON lr.report_id=r.id
                             WHERE r.organization_id=? GROUP BY r.id ORDER BY r.received_at DESC""",(org_id,)).fetchall()

def list_report_sample_link_history(org_id, report_id):
    with transaction() as db:
        return db.execute("""SELECT h.*,s.sample_code,rr.version_number
                             FROM report_sample_link_history h
                             JOIN reports r ON r.id=h.report_id
                             JOIN samples s ON s.id=h.sample_id
                             JOIN report_revisions rr ON rr.id=h.report_revision_id
                             WHERE r.organization_id=? AND h.report_id=?
                             ORDER BY rr.version_number DESC,h.archived_at DESC""",
                          (org_id,report_id)).fetchall()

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
    review_id=new_id()
    audit_org=ensure_default_organization()
    with transaction() as db:
        row=db.execute("SELECT id,verification_status FROM technical_sources WHERE id=?",(source_id,)).fetchone()
        if not row: raise ValueError("Fonte técnica não encontrada.")
        if row["verification_status"]==verification_status:
            raise ValueError("A fonte já está nesse estado; registre uma nova revisão somente quando houver nova avaliação.")
        db.execute("UPDATE technical_sources SET verification_status=? WHERE id=?",
                   (verification_status,source_id))
        db.execute("""INSERT INTO technical_source_reviews(
          id,source_id,verification_status,reviewer_label,reason)
          VALUES(?,?,?,?,?)""",(review_id,source_id,verification_status,reviewer,reason))
        _audit_event(
            db,audit_org,"technical_source",source_id,
            "verification_"+verification_status,reviewer,reason,
            {"verification_status":row["verification_status"]},
            {"verification_status":verification_status},
        )
        if verification_status != "verified":
            dependent_links = db.execute(
                """SELECT DISTINCT l.id,l.status
                   FROM lab_result_catalog_links l
                   JOIN analytical_compatibilities ac ON ac.id=l.compatibility_id
                   JOIN analytical_methods am ON am.id=ac.method_id
                   WHERE COALESCE(ac.source_id,am.source_id)=?
                     AND l.status IN ('pending_review','approved')""",
                (source_id,),
            ).fetchall()
            dependent_link_ids = {item["id"] for item in dependent_links}
            for item in dependent_links:
                db.execute(
                    "UPDATE lab_result_catalog_links SET status='superseded' WHERE id=?",
                    (item["id"],),
                )
                _audit_event(
                    db,audit_org,"lab_result_catalog_link",item["id"],
                    "superseded_on_source_revocation",reviewer,reason,
                    {"status":item["status"]},{"status":"superseded"},
                )
            dependent_normalizations = db.execute(
                """SELECT DISTINCT n.id,n.status
                   FROM lab_result_normalizations n
                   LEFT JOIN unit_conversion_rules cr ON cr.id=n.conversion_rule_id
                   WHERE n.status IN ('pending_review','approved')
                     AND (
                       n.catalog_link_id IN (
                         SELECT l.id FROM lab_result_catalog_links l
                         JOIN analytical_compatibilities ac ON ac.id=l.compatibility_id
                         JOIN analytical_methods am ON am.id=ac.method_id
                         WHERE COALESCE(ac.source_id,am.source_id)=?
                       )
                       OR cr.source_id=?
                     )""",
                (source_id,source_id),
            ).fetchall()
            for item in dependent_normalizations:
                db.execute(
                    "UPDATE lab_result_normalizations SET status='superseded' WHERE id=?",
                    (item["id"],),
                )
                _audit_event(
                    db,audit_org,"lab_result_normalization",item["id"],
                    "superseded_on_source_revocation",reviewer,reason,
                    {"status":item["status"]},{"status":"superseded"},
                )
    return review_id

def list_technical_source_reviews(source_id):
    with transaction() as db:
        return db.execute("""SELECT * FROM technical_source_reviews
          WHERE source_id=? ORDER BY created_at DESC,id DESC""",(source_id,)).fetchall()

VALID_DIMENSIONS = {
    "dimensionless","mass_concentration","molar_concentration","charge_concentration",
    "mass_fraction","volume_fraction","length","area","volume","mass","time",
    "temperature","pressure","electrical_conductivity",
}


def create_catalog_item(table, code, name, dimension=None, description=None, unit_name=None, definition=None):
    definitions={
        "matrices":("name","description"),
        "parameters":("preferred_name","description"),
        "measurement_units":("symbol","name","dimension","definition"),
    }
    if table not in definitions: raise ValueError("Tipo de item de catálogo inválido.")
    code=(code or "").strip(); name=(name or "").strip()
    if not code or not name: raise ValueError("Código e nome/símbolo são obrigatórios.")
    if table in {"parameters","measurement_units"}:
        dimension=(dimension or "").strip()
        if not dimension: raise ValueError("A dimensão é obrigatória para parâmetros e unidades.")
        if dimension not in VALID_DIMENSIONS: raise ValueError("Dimensão fora da lista controlada.")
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

def set_catalog_item_status(table, item_id, status, reviewer_label, reason):
    reviewer=(reviewer_label or "").strip()
    reason=(reason or "").strip()
    if not reviewer: raise ValueError("Identifique o responsável pela revisão do item.")
    if not reason: raise ValueError("Informe o motivo da alteração do estado.")
    if table not in {"matrices","parameters","measurement_units","analytical_methods"}:
        raise ValueError("Tipo de item de catálogo inválido.")
    if status not in {"under_review","approved","suspended","obsolete"}:
        raise ValueError("Estado de catálogo inválido.")
    audit_org=ensure_default_organization()
    transitions={
        "draft":{"under_review"},
        "under_review":{"approved","suspended"},
        "approved":{"suspended","obsolete"},
        "suspended":{"under_review","obsolete"},
        "obsolete":set(),
    }
    with transaction() as db:
        row=db.execute(f"SELECT * FROM {table} WHERE id=?",(item_id,)).fetchone()
        if not row: raise ValueError("Item de catálogo não encontrado.")
        current=row["status"]
        if status not in transitions.get(current,set()):
            raise ValueError(f"Transição de {current} para {status} não permitida.")
        if status=="approved" and table=="analytical_methods":
            source=db.execute("SELECT verification_status FROM technical_sources WHERE id=?",(row["source_id"],)).fetchone()
            if not source or source["verification_status"]!="verified":
                raise ValueError("Método exige fonte técnica verificada.")
        db.execute(f"UPDATE {table} SET status=? WHERE id=?",(status,item_id))
        _audit_event(db,audit_org,table,item_id,"status_"+status,reviewer,reason,
                     {"status":current},{"status":status})

def create_analytical_compatibility(matrix_id, parameter_id, method_id,
                                    input_unit_id, normalized_unit_id=None,
                                    source_id=None, conditions=None, limitations=None,
                                    version_number=1, valid_from=None, valid_until=None):
    if int(version_number)<1: raise ValueError("A versão deve ser maior que zero.")
    valid_from=_parse_iso_date(valid_from,"Início da vigência")
    valid_until=_parse_iso_date(valid_until,"Fim da vigência")
    if valid_from and valid_until and date.fromisoformat(valid_until)<date.fromisoformat(valid_from):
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
                                    reason, reviewed_at=None):
    reviewer=(reviewer_label or "").strip()
    reason=(reason or "").strip()
    if not reviewer: raise ValueError("Identifique o revisor da compatibilidade.")
    if not reason: raise ValueError("Informe o motivo da decisão.")
    audit_org=ensure_default_organization()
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
        if row["status"] not in {"draft","under_review","suspended"}:
            raise ValueError("Compatibilidade não está disponível para revisão.")
        if row["status"]=="suspended" and row["review_decision"]!="rejected":
            raise ValueError("Somente compatibilidade rejeitada pode voltar à revisão.")
        if approved:
            if any(row[k]!="approved" for k in
                   ("matrix_status","parameter_status","method_status","input_status")):
                raise ValueError("Todos os itens relacionados precisam estar aprovados.")
            source_id=row["source_id"] or row["method_source_id"]
            source=db.execute("SELECT verification_status FROM technical_sources WHERE id=?",(source_id,)).fetchone() if source_id else None
            if not source or source["verification_status"]!="verified":
                raise ValueError("Compatibilidade exige fonte técnica verificada.")
            if not _is_within_validity(row["valid_from"],row["valid_until"]):
                raise ValueError("A compatibilidade está fora da vigência atual do calendário local.")
            if row["parameter_dimension"] and row["input_dimension"] and row["parameter_dimension"]!=row["input_dimension"]:
                raise ValueError("A dimensão da unidade de entrada não corresponde ao parâmetro.")
            if row["normalized_unit_id"]:
                if row["normalized_status"]!="approved":
                    raise ValueError("A unidade normalizada precisa estar aprovada.")
                if row["input_dimension"] and row["normalized_dimension"] and row["input_dimension"]!=row["normalized_dimension"]:
                    raise ValueError("Unidades de dimensões diferentes não podem ser associadas.")
        status="approved" if approved else "suspended"
        decision="approved" if approved else "rejected"
        db.execute("""UPDATE analytical_compatibilities
            SET status=?,review_decision=?,reviewer_label=?,reviewed_at=COALESCE(?,CURRENT_TIMESTAMP)
            WHERE id=?""",(status,decision,reviewer,reviewed_at,compatibility_id))
        _audit_event(db,audit_org,"analytical_compatibility",compatibility_id,
                     "review_"+decision,reviewer,reason,
                     {"status":row["status"],"review_decision":row["review_decision"]},
                     {"status":status,"review_decision":decision})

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
        result=db.execute("""SELECT lr.quality_status,lr.record_status,r.status AS report_status
            FROM lab_results lr JOIN reports r ON r.id=lr.report_id
            WHERE lr.id=? AND r.organization_id=?""",(result_id,org_id)).fetchone()
        if not result: raise ValueError("Resultado não encontrado nesta organização.")
        if result["record_status"]!="active" or result["report_status"]!="accepted" or result["quality_status"] not in {"accepted","accepted_with_warning"}:
            raise ValueError("Somente resultados aceitos na conferência laboratorial podem receber proposta de associação.")
        compatibility=db.execute("""SELECT id,version_number,status FROM analytical_compatibilities WHERE id=?""",(compatibility_id,)).fetchone()
        valid,validation_error=_compatibility_validation(db,compatibility_id)
        if not compatibility or not valid:
            raise ValueError(validation_error or "A compatibilidade analítica precisa existir e estar aprovada.")
        db.execute("""INSERT INTO lab_result_catalog_links(
            id,organization_id,lab_result_id,compatibility_id,compatibility_version,reason)
            VALUES(?,?,?,?,?,?)""",(rid,org_id,result_id,compatibility_id,compatibility["version_number"],reason))
        db.execute("""INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,reason)
            VALUES(?,?,?,?,?,?)""",(new_id(),org_id,"lab_result_catalog_link",rid,"proposed",reason))
    return rid


# Funções de suporte preservadas durante a revisão de conversões.

def _parse_decimal_result(value_text):
    raw=(value_text or "").strip().replace(" ","")
    # Um ponto seguido de exatamente três algarismos pode representar milhar
    # ou decimal. Sem convenção declarada, não inferir: exigir revisão manual.
    if re.fullmatch(r"[+-]?[0-9]{1,3}\.[0-9]{3}", raw):
        raise ValueError("Separador numérico ambíguo; mantenha o valor original para revisão manual.")
    if not raw or not re.fullmatch(r"[+-]?(?:[0-9]+(?:[.,][0-9]+)?|[.,][0-9]+)",raw):
        raise ValueError("Valor não é um número decimal inequívoco; mantenha-o para revisão manual.")
    try: value=Decimal(raw.replace(",","."))
    except InvalidOperation: raise ValueError("Valor decimal inválido.")
    if not value.is_finite(): raise ValueError("Valor deve ser finito.")
    return value
