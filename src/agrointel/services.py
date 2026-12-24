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
