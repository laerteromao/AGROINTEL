"""Serviços e validações centrais do MVP."""
from uuid import uuid4
import json
from decimal import Decimal, InvalidOperation
import re
from .database import transaction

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
    with transaction() as db:
        return db.execute("""SELECT f.id,f.code,f.name,p.name AS property_name
            FROM fields f JOIN properties p ON p.id=f.property_id
            WHERE f.organization_id=? AND f.status='active'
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
            today=db.execute("SELECT date('now')").fetchone()[0]
            if (link["valid_from"] and link["valid_from"]>today) or (link["valid_until"] and link["valid_until"]<today):
                raise ValueError("A compatibilidade não está vigente na data da revisão.")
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


def create_lab_result_normalization(org_id, result_id, catalog_link_id,
                                    reason, conversion_rule_id=None):
    reason=(reason or "").strip()
    if not reason: raise ValueError("Informe a justificativa da normalização.")
    rid=new_id()
    with transaction() as db:
        row=db.execute("""SELECT lr.original_value_text,lr.original_unit_text,lr.record_status,
          l.status AS link_status,l.compatibility_version,ac.version_number,
          ac.input_unit_id,ac.normalized_unit_id,iu.symbol AS input_symbol
          FROM lab_results lr JOIN reports r ON r.id=lr.report_id
          JOIN lab_result_catalog_links l ON l.lab_result_id=lr.id
          JOIN analytical_compatibilities ac ON ac.id=l.compatibility_id
          JOIN measurement_units iu ON iu.id=ac.input_unit_id
          WHERE lr.id=? AND l.id=? AND l.organization_id=? AND r.organization_id=?""",
          (result_id,catalog_link_id,org_id,org_id)).fetchone()
        if not row or row["record_status"]!="active" or row["link_status"]!="approved" or row["version_number"]!=row["compatibility_version"]:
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
        db.execute("""INSERT INTO audit_events(id,organization_id,entity_type,entity_id,action,reason)
          VALUES(?,?,?,?,?,?)""",(new_id(),org_id,"lab_result_normalization",rid,"proposed",reason))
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
        _audit_event(db,org_id,"lab_result_normalization",normalization_id,status,reviewer,reason,
                     {"status":row["status"],"normalized_value":row["normalized_value_decimal"]},
                     {"status":status,"normalized_value":row["normalized_value"]})


def list_lab_result_normalizations(org_id, result_id=None):
    with transaction() as db:
        sql="""SELECT n.*,u.symbol AS normalized_unit_symbol FROM lab_result_normalizations n
          JOIN measurement_units u ON u.id=n.normalized_unit_id
          WHERE n.organization_id=?"""
        args=[org_id]
        if result_id: sql+=" AND n.lab_result_id=?"; args.append(result_id)
        return db.execute(sql+" ORDER BY n.created_at DESC",args).fetchall()
