"""Serviços e validações centrais do MVP."""
from uuid import uuid4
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
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action) VALUES(?,?,?,?,?)",(new_id(),org_id,"laboratory",rid,"created"))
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
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action) VALUES(?,?,?,?,?)",(new_id(),org_id,"report",rid,"created"))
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
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action) VALUES(?,?,?,?,?)",(new_id(),org_id,"report_sample",report_id,"sample_linked"))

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
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action) VALUES(?,?,?,?,?)",(new_id(),org_id,"lab_result",rid,"transcribed"))
    return rid

def review_report_sample(org_id, report_id, sample_id, accepted):
    status="confirmed" if accepted else "rejected"
    with transaction() as db:
        if not db.execute("SELECT 1 FROM reports WHERE id=? AND organization_id=? AND status='pending_review'",(report_id,org_id)).fetchone(): raise ValueError("Laudo não está disponível para conferência.")
        cur=db.execute("UPDATE report_samples SET link_status=? WHERE report_id=? AND sample_id=? AND EXISTS (SELECT 1 FROM samples s WHERE s.id=report_samples.sample_id AND s.organization_id=?)",(status,report_id,sample_id,org_id))
        if cur.rowcount!=1: raise ValueError("Vínculo laudo-amostra não encontrado.")
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action) VALUES(?,?,?,?,?)",(new_id(),org_id,"report_sample",report_id,"link_"+status))

def review_lab_result(org_id, result_id, quality_status, notes=""):
    allowed={"accepted","accepted_with_warning","restricted","rejected_for_use"}
    if quality_status not in allowed: raise ValueError("Estado de conferência inválido.")
    with transaction() as db:
        row=db.execute("""SELECT r.id FROM lab_results lr JOIN reports r ON r.id=lr.report_id
                          JOIN report_samples rs ON rs.report_id=lr.report_id AND rs.sample_id=lr.sample_id\n                          WHERE lr.id=? AND r.organization_id=? AND r.status='pending_review' AND rs.link_status='confirmed'""",(result_id,org_id)).fetchone()
        if not row: raise ValueError("Resultado não encontrado, vínculo não confirmado ou laudo já encerrado.")
        db.execute("UPDATE lab_results SET quality_status=?,notes=COALESCE(?,notes) WHERE id=?",(quality_status,notes.strip() or None,result_id))
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,reason) VALUES(?,?,?,?,?,?)",(new_id(),org_id,"lab_result",result_id,"reviewed",notes.strip() or None))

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
        db.execute("INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,reason) VALUES(?,?,?,?,?,?)",(new_id(),org_id,"report",report_id,status,review_notes.strip() or None))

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
