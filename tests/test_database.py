import os,tempfile,unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from agrointel.database import initialize_database,transaction,integrity_report
from agrointel.services import ensure_default_organization,create_property,create_field,create_sample
class DatabaseTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); os.environ["AGROINTEL_DATA_DIR"]=self.tmp.name; initialize_database(); self.org=ensure_default_organization()
 def tearDown(self):
  os.environ.pop("AGROINTEL_DATA_DIR",None); self.tmp.cleanup()
 def test_hierarchy(self):
  p=create_property(self.org,"Fazenda teste",area_ha=100); f=create_field(self.org,p,"T01",area_ha=25); s=create_sample(self.org,"AM001",depth_top_cm=0,depth_bottom_cm=10,field_ids=[f])
  with transaction() as db:
   self.assertEqual(db.execute("SELECT COUNT(*) FROM properties").fetchone()[0],1); self.assertEqual(db.execute("SELECT COUNT(*) FROM fields").fetchone()[0],1); self.assertEqual(db.execute("SELECT COUNT(*) FROM samples WHERE id=?",(s,)).fetchone()[0],1)
 def test_invalid_area(self):
  with self.assertRaises(ValueError): create_property(self.org,"Fazenda",area_ha=-1)
 def test_inverted_depth(self):
  with self.assertRaises(ValueError): create_sample(self.org,"AM002",depth_top_cm=20,depth_bottom_cm=10)
 def test_partial_depth_rejected(self):
  with self.assertRaises(ValueError): create_sample(self.org,"AM003",depth_top_cm=0)
  with self.assertRaises(ValueError): create_sample(self.org,"AM004",depth_bottom_cm=10)
 def test_duplicate_field_link_rejected(self):
  p=create_property(self.org,"Fazenda"); f=create_field(self.org,p,"T01")
  with self.assertRaises(ValueError): create_sample(self.org,"AM005",field_ids=[f,f])
 def test_foreign_keys(self):
  with transaction() as db: self.assertEqual(db.execute("PRAGMA foreign_keys").fetchone()[0],1)
 def test_integrity(self):
  r=integrity_report(); self.assertEqual(r["integrity"],"ok"); self.assertEqual(r["foreign_key_violations"],[])
 def test_lab_flow_preserves_original_values(self):
  from agrointel.services import create_laboratory,create_report,link_report_sample,add_lab_result,review_report_sample,review_lab_result,close_report_review,list_lab_results,list_reports
  sample=create_sample(self.org,"AM-LAB-01")
  lab=create_laboratory(self.org,"Laboratório fictício")
  report=create_report(self.org,"LAUDO-001",lab,document_filename="laudo-teste.pdf",document_sha256="a"*64)
  link_report_sample(self.org,report,sample,"PONTO 01")
  review_report_sample(self.org,report,sample,True)
  result=add_lab_result(self.org,report,sample,"Fósforo (P)","12,5","mg/dm³")
  review_lab_result(self.org,result,"accepted")
  close_report_review(self.org,report,True,"Conferência fictícia")
  row=list_lab_results(self.org,report)[0]
  self.assertEqual(row["original_value_text"],"12,5")
  self.assertEqual(row["original_unit_text"],"mg/dm³")
  self.assertIsNone(row["normalized_value"])
  self.assertEqual(list_reports(self.org)[0]["status"],"accepted")
 def test_cannot_close_report_with_pending_review(self):
  from agrointel.services import create_report,close_report_review
  report=create_report(self.org,"LAUDO-PENDENTE")
  with self.assertRaises(ValueError): close_report_review(self.org,report,True)
 def test_lab_result_requires_link(self):
  from agrointel.services import create_report,add_lab_result
  sample=create_sample(self.org,"AM-SEM-VINCULO")
  report=create_report(self.org,"LAUDO-SEM-VINCULO")
  with self.assertRaises(ValueError): add_lab_result(self.org,report,sample,"pH","5,2")

 def test_lab_result_requires_confirmed_link(self):
  from agrointel.services import create_report,link_report_sample,add_lab_result
  sample=create_sample(self.org,"AM-VINCULO-PENDENTE")
  report=create_report(self.org,"LAUDO-VINCULO-PENDENTE")
  link_report_sample(self.org,report,sample,"PONTO PENDENTE")
  with self.assertRaises(ValueError): add_lab_result(self.org,report,sample,"pH","5,2")


 def test_v4_schema_and_integrity_triggers(self):
  from agrointel.services import create_laboratory,create_report,link_report_sample,review_report_sample,add_lab_result
  other_org="org-other"
  with transaction() as db: db.execute("INSERT INTO organizations(id,name) VALUES(?,?)",(other_org,"Outra organização"))
  prop=create_property(self.org,"Fazenda A"); field=create_field(self.org,prop,"T01")
  other_prop=create_property(other_org,"Fazenda B"); other_field=create_field(other_org,other_prop,"T01")
  sample=create_sample(self.org,"AM-V4",field_ids=[field])
  with self.assertRaises(Exception):
   with transaction() as db: db.execute("UPDATE sample_territory_links SET field_id=? WHERE sample_id=?",(other_field,sample))
  other_sample_id=create_sample(other_org,"AM-OUTRA-ORG")
  lab=create_laboratory(self.org,"Lab V4")
  report=create_report(self.org,"LAUDO-V4",lab)
  link_report_sample(self.org,report,sample,"PONTO V4")
  review_report_sample(self.org,report,sample,True)
  add_lab_result(self.org,report,sample,"pH","5,4")
  with self.assertRaises(Exception):
   with transaction() as db: db.execute("UPDATE report_samples SET link_status='rejected' WHERE report_id=? AND sample_id=?",(report,sample))
  with self.assertRaises(Exception):
   with transaction() as db: db.execute("DELETE FROM report_samples WHERE report_id=? AND sample_id=?",(report,sample))
  with self.assertRaises(Exception):
   with transaction() as db: db.execute("UPDATE lab_results SET sample_id=NULL WHERE report_id=?",(report,))
  with self.assertRaises(Exception):
   with transaction() as db: db.execute("UPDATE report_samples SET sample_id=? WHERE report_id=?",(other_sample_id,report))
 def test_schema_version_thirteen(self):
  with transaction() as db:
   self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0],15)

 def test_rejected_sample_link_cannot_make_report_accepted(self):
  from agrointel.services import create_report,link_report_sample,review_report_sample,close_report_review,list_reports
  sample=create_sample(self.org,"AM-REJEITADA")
  report=create_report(self.org,"LAUDO-AM-REJEITADA")
  link_report_sample(self.org,report,sample,"PONTO DIVERGENTE")
  review_report_sample(self.org,report,sample,False)
  with self.assertRaises(ValueError):
   close_report_review(self.org,report,True,"Vínculo rejeitado")
  close_report_review(self.org,report,False,"Laudo rejeitado após divergência de identificação")
  self.assertEqual(list_reports(self.org)[0]["status"],"rejected")

 def test_closed_report_cannot_receive_new_results_or_links(self):
  from agrointel.services import create_report,close_report_review,link_report_sample,add_lab_result
  sample=create_sample(self.org,"AM-LAUDO-FECHADO")
  report=create_report(self.org,"LAUDO-FECHADO")
  close_report_review(self.org,report,False,"Encerrado para teste")
  with self.assertRaises(ValueError):
   link_report_sample(self.org,report,sample,"PONTO 1")
  with self.assertRaises(ValueError):
   add_lab_result(self.org,report,sample,"pH","5,2")


 def test_technical_source_verification_requires_reviewer_and_preserves_history(self):
  from agrointel.services import create_technical_source,verify_technical_source,list_technical_source_reviews
  source=create_technical_source("Fonte auditável de teste")
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE technical_sources SET verification_status='verified' WHERE id=?",(source,))
  with self.assertRaises(ValueError):
   verify_technical_source(source,"verified","","")
  verify_technical_source(source,"under_review","Revisor A","Documentação recebida para análise")
  verify_technical_source(source,"verified","Revisor B","Metadados e método conferidos")
  rows=list_technical_source_reviews(source)
  self.assertEqual(len(rows),2)
  self.assertEqual({row["verification_status"] for row in rows},{"under_review","verified"})
  self.assertEqual({row["reviewer_label"] for row in rows},{"Revisor A","Revisor B"})
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE technical_sources SET reviewer_label='Outro',review_reason='Sobrescrever revisão' WHERE id=?",(source,))
  self.assertTrue(all(row["snapshot_json"] for row in rows))
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE technical_sources SET title='Fonte alterada após revisão' WHERE id=?",(source,))
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE technical_sources SET verification_status='rejected' WHERE id=?",(source,))
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE technical_sources SET verification_status='unverified' WHERE id=?",(source,))
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE technical_source_reviews SET reason='alterado' WHERE id=?",(second,))
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("DELETE FROM technical_source_reviews WHERE id=?",(first,))

 def test_catalog_items_start_as_draft_and_source_unverified(self):
  from agrointel.services import create_technical_source,create_catalog_item,list_technical_catalog
  source=create_technical_source("Fonte técnica fictícia")
  matrix=create_catalog_item("matrices","SOIL","Solo")
  parameter=create_catalog_item("parameters","PH","pH",dimension="dimensionless")
  unit=create_catalog_item("measurement_units","UN","1",dimension="dimensionless",unit_name="adimensional")
  catalog=list_technical_catalog()
  self.assertEqual(catalog["sources"][0]["verification_status"],"unverified")
  self.assertTrue(all(row["status"]=="draft" for key in ("matrices","parameters","units") for row in catalog[key]))
  self.assertIsNotNone(source); self.assertIsNotNone(matrix); self.assertIsNotNone(parameter); self.assertIsNotNone(unit)

 def test_method_cannot_be_approved_without_verified_source(self):
  from agrointel.services import create_technical_source,create_analytical_method,set_catalog_item_status
  source=create_technical_source("Fonte pendente")
  method=create_analytical_method("M-01","Método fictício",source)
  with self.assertRaises(ValueError):
   set_catalog_item_status("analytical_methods",method,"approved","Revisor teste","Fonte verificada e método conferido")

 def test_compatibility_requires_approved_items_and_verified_source(self):
  from agrointel.services import (create_technical_source,verify_technical_source,
   create_catalog_item,create_analytical_method,set_catalog_item_status,
   create_analytical_compatibility,review_analytical_compatibility)
  source=create_technical_source("Referência fictícia")
  verify_technical_source(source,"verified","Revisor teste","Fonte fictícia conferida para teste")
  matrix=create_catalog_item("matrices","MAT-01","Matriz")
  parameter=create_catalog_item("parameters","PAR-01","Parâmetro",dimension="mass_concentration")
  unit=create_catalog_item("measurement_units","UNIT-01","mg/L",dimension="mass_concentration",unit_name="miligrama por litro")
  method=create_analytical_method("MET-01","Método de ensaio",source)
  compatibility=create_analytical_compatibility(matrix,parameter,method,unit,source_id=source)
  with self.assertRaises(ValueError):
   create_analytical_compatibility(matrix,parameter,method,unit,source_id=source,version_number=2)
  with self.assertRaises(ValueError):
   review_analytical_compatibility(compatibility,True,"Revisor teste","Compatibilidade e critérios técnicos conferidos")
  for table,item in (("matrices",matrix),("parameters",parameter),("measurement_units",unit),("analytical_methods",method)):
   set_catalog_item_status(table,item,"approved","Revisor teste","Metadados e evidência conferidos")
  review_analytical_compatibility(compatibility,True,"Revisor teste","Compatibilidade técnica conferida no teste")
  with transaction() as db:
   self.assertEqual(db.execute("SELECT status FROM analytical_compatibilities WHERE id=?",(compatibility,)).fetchone()[0],"approved")
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE analytical_compatibilities SET reviewer_label='Outro',review_reason='Sobrescrever decisão' WHERE id=?",(compatibility,))
  with self.assertRaises(ValueError):
   review_analytical_compatibility(compatibility,True,"Outro revisor","Tentativa de sobrescrever decisão final")
  with self.assertRaises(Exception):
   set_catalog_item_status("matrices",matrix,"suspended","Revisor teste","Tentativa de suspender matriz em uso")
  for table,item in (("parameters",parameter),("measurement_units",unit),("analytical_methods",method)):
   with self.assertRaises(Exception):
    set_catalog_item_status(table,item,"suspended","Revisor teste","Tentativa de suspender item em uso")
  review_analytical_compatibility(compatibility,False,"Revisor teste","Suspensão da compatibilidade para liberar a matriz")
  with self.assertRaises(ValueError):
   review_analytical_compatibility(compatibility,True,"Revisor teste","Tentativa de reaprovar sem nova versão")
  set_catalog_item_status("matrices",matrix,"suspended","Revisor teste","Matriz suspensa após suspender dependência")
  for table,item in (("parameters",parameter),("measurement_units",unit),("analytical_methods",method)):
   set_catalog_item_status(table,item,"suspended","Revisor teste","Item suspenso após dependência")

 def test_compatibility_blocks_dimension_mismatch(self):
  from agrointel.services import (create_technical_source,verify_technical_source,
   create_catalog_item,create_analytical_method,set_catalog_item_status,
   create_analytical_compatibility,review_analytical_compatibility)
  source=create_technical_source("Referência de teste"); verify_technical_source(source,"verified","Revisor teste","Fonte fictícia conferida para teste")
  matrix=create_catalog_item("matrices","MAT-D","Matriz")
  parameter=create_catalog_item("parameters","PAR-D","Parâmetro",dimension="mass_concentration")
  unit=create_catalog_item("measurement_units","UNIT-D","pH",dimension="dimensionless",unit_name="unidade de pH")
  method=create_analytical_method("MET-D","Método",source)
  compatibility=create_analytical_compatibility(matrix,parameter,method,unit,source_id=source)
  for table,item in (("matrices",matrix),("parameters",parameter),("measurement_units",unit),("analytical_methods",method)):
   set_catalog_item_status(table,item,"approved","Revisor teste","Item técnico fictício revisado")
  with self.assertRaises(ValueError):
   review_analytical_compatibility(compatibility,True,"Revisor teste","Compatibilidade técnica conferida no teste")

 def _accepted_lab_result_for_catalog_test(self):
  from agrointel.services import (create_report,link_report_sample,review_report_sample,
   add_lab_result,review_lab_result,close_report_review)
  sample=create_sample(self.org,"AM-CATALOG-LINK")
  report=create_report(self.org,"LAUDO-CATALOG-LINK")
  link_report_sample(self.org,report,sample,"PONTO 1")
  review_report_sample(self.org,report,sample,True)
  result=add_lab_result(self.org,report,sample,"pH","5,4","unidade fictícia")
  review_lab_result(self.org,result,"accepted")
  close_report_review(self.org,report,True,"Conferência de teste")
  return result

 def _approved_compatibility_for_catalog_test(self):
  from agrointel.services import (create_technical_source,verify_technical_source,
   create_catalog_item,create_analytical_method,set_catalog_item_status,
   create_analytical_compatibility,review_analytical_compatibility)
  source=create_technical_source("Fonte fictícia para teste")
  verify_technical_source(source,"verified","Revisor teste","Fonte fictícia conferida para teste")
  matrix=create_catalog_item("matrices","MAT-LINK","Matriz fictícia")
  parameter=create_catalog_item("parameters","PAR-LINK","Parâmetro fictício",dimension="dimensionless")
  unit=create_catalog_item("measurement_units","UNIT-LINK","1",dimension="dimensionless",unit_name="adimensional")
  method=create_analytical_method("MET-LINK","Método fictício",source)
  for table,item in (("matrices",matrix),("parameters",parameter),("measurement_units",unit),("analytical_methods",method)):
   set_catalog_item_status(table,item,"approved","Revisor teste","Item técnico fictício revisado")
  compatibility=create_analytical_compatibility(matrix,parameter,method,unit,source_id=source)
  review_analytical_compatibility(compatibility,True,"Revisor catálogo","Associação técnica revisada para cenário fictício")
  return compatibility

 def test_result_catalog_link_requires_accepted_result_and_approved_compatibility(self):
  from agrointel.services import (create_report,link_report_sample,review_report_sample,
   add_lab_result,create_lab_result_catalog_link)
  sample=create_sample(self.org,"AM-CATALOG-PENDING")
  report=create_report(self.org,"LAUDO-CATALOG-PENDING")
  link_report_sample(self.org,report,sample,"PONTO 1")
  review_report_sample(self.org,report,sample,True)
  result=add_lab_result(self.org,report,sample,"pH","5,4","1")
  compatibility=self._approved_compatibility_for_catalog_test()
  with self.assertRaises(ValueError):
   create_lab_result_catalog_link(self.org,result,compatibility,"Teste pendente")
  accepted=self._accepted_lab_result_for_catalog_test()
  with self.assertRaises(ValueError):
   create_lab_result_catalog_link(self.org,accepted,"compatibilidade-inexistente","Teste")

 def test_result_catalog_link_requires_human_review_and_preserves_original(self):
  from agrointel.services import (create_lab_result_catalog_link,review_lab_result_catalog_link,
   list_lab_results,list_lab_result_catalog_links)
  result=self._accepted_lab_result_for_catalog_test()
  compatibility=self._approved_compatibility_for_catalog_test()
  link=create_lab_result_catalog_link(self.org,result,compatibility,"Associação explícita para teste")
  with self.assertRaises(ValueError):
   review_lab_result_catalog_link(self.org,link,True,"")
  review_lab_result_catalog_link(self.org,link,True,"Revisor de teste")
  row=list_lab_result_catalog_links(self.org,result)[0]
  with transaction() as db: report_id=db.execute("SELECT report_id FROM lab_results WHERE id=?",(result,)).fetchone()[0]
  original=list_lab_results(self.org,report_id)[0]
  self.assertEqual(row["status"],"approved")
  self.assertEqual(row["compatibility_version"],row["catalog_version"])
  self.assertEqual(original["original_value_text"],"5,4")
  self.assertEqual(original["original_unit_text"],"unidade fictícia")
  self.assertIsNone(original["normalized_value"])

 def test_result_catalog_link_rejects_cross_organization_scope(self):
  from agrointel.services import (create_lab_result_catalog_link,create_technical_source,
   verify_technical_source,create_catalog_item,create_analytical_method,
   set_catalog_item_status,create_analytical_compatibility,review_analytical_compatibility,
   create_report,link_report_sample,review_report_sample,add_lab_result,review_lab_result,close_report_review)
  other="org-catalog-other"
  with transaction() as db: db.execute("INSERT INTO organizations(id,name) VALUES(?,?)",(other,"Outra organização"))
  sample=create_sample(self.org,"AM-CROSS")
  report=create_report(self.org,"LAUDO-CROSS")
  link_report_sample(self.org,report,sample,"PONTO")
  review_report_sample(self.org,report,sample,True)
  result=add_lab_result(self.org,report,sample,"pH","5,4","1")
  review_lab_result(self.org,result,"accepted"); close_report_review(self.org,report,True,"Teste")
  compatibility=self._approved_compatibility_for_catalog_test()
  with self.assertRaises(ValueError):
   create_lab_result_catalog_link(other,result,compatibility,"Tentativa cruzada")


 def test_normalization_requires_approved_link_and_preserves_original(self):
  from agrointel.services import (create_lab_result_catalog_link,create_lab_result_normalization,
   review_lab_result_normalization,list_lab_result_normalizations,list_lab_results)
  result=self._accepted_lab_result_for_catalog_test()
  compatibility=self._approved_compatibility_for_catalog_test()
  link=create_lab_result_catalog_link(self.org,result,compatibility,"Vínculo de teste")
  from agrointel.services import review_lab_result_catalog_link
  review_lab_result_catalog_link(self.org,link,True,"Revisor do vínculo")
  normalization=create_lab_result_normalization(self.org,result,link,"Padronização sem conversão de unidade")
  review_lab_result_normalization(self.org,normalization,True,"Revisor da normalização")
  row=list_lab_result_normalizations(self.org,result)[0]
  self.assertEqual(row["status"],"approved")
  self.assertEqual(row["normalized_value_decimal"],"5.4")
  report_id=None
  with transaction() as db: report_id=db.execute("SELECT report_id FROM lab_results WHERE id=?",(result,)).fetchone()[0]
  original=list_lab_results(self.org,report_id)[0]
  self.assertEqual(original["original_value_text"],"5,4")
  self.assertIsNone(original["normalized_value"])

 def test_normalization_rejects_ambiguous_numeric_text(self):
  from agrointel.services import (create_lab_result_catalog_link,create_lab_result_normalization,
   review_lab_result_catalog_link)
  result=self._accepted_lab_result_for_catalog_test()
  with transaction() as db: db.execute("UPDATE lab_results SET original_value_text='1.234,5' WHERE id=?",(result,))
  compatibility=self._approved_compatibility_for_catalog_test()
  link=create_lab_result_catalog_link(self.org,result,compatibility,"Teste numérico")
  review_lab_result_catalog_link(self.org,link,True,"Revisor do vínculo")
  with self.assertRaises(ValueError):
   create_lab_result_normalization(self.org,result,link,"Formato numérico ambíguo")

 def test_catalog_item_version_preserves_predecessor_and_lineage(self):
  from agrointel.services import create_catalog_item,set_catalog_item_status,create_catalog_item_version,list_catalog_item_versions
  original=create_catalog_item("matrices","MAT-V1","Matriz versão inicial",description="Descrição inicial")
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("INSERT INTO matrices(id,code,name,version_number) VALUES('root-v2','MAT-ROOT-V2','Raiz inválida',2)")
  set_catalog_item_status("matrices",original,"approved","Revisor A","Matriz fictícia revisada para teste")
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE matrices SET reviewer_label='Outro',review_reason='Sobrescrever autoria' WHERE id=?",(original,))
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE matrices SET status='draft',reviewer_label='Revisor',review_reason='Reabrir rascunho' WHERE id=?",(original,))
  successor=create_catalog_item_version(
   "matrices",original,"MAT-V2","Revisor B","Nova versão por alteração controlada",
   changes={"name":"Matriz versão seguinte","description":"Descrição revisada"}
  )
  versions=list_catalog_item_versions("matrices",original)
  self.assertEqual([row["id"] for row in versions],[original,successor])
  self.assertEqual([row["id"] for row in list_catalog_item_versions("matrices",successor)],[original,successor])
  self.assertEqual(versions[0]["status"],"obsolete")
  self.assertEqual(versions[1]["status"],"draft")
  self.assertEqual(versions[1]["version_number"],2)
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE analytical_compatibilities SET status='under_review',reviewer_label='Revisor',review_reason='Reativar' WHERE id=?",(compatibility,))
  self.assertEqual(versions[1]["supersedes_id"],original)
  self.assertEqual(versions[0]["name"],"Matriz versão inicial")
  self.assertEqual(versions[1]["name"],"Matriz versão seguinte")
  with self.assertRaises(ValueError):
   set_catalog_item_status("matrices",original,"under_review","Revisor","Tentativa de reativar versão obsoleta")
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE matrices SET status='under_review',reviewer_label='Revisor',review_reason='Reativar' WHERE id=?",(original,))
  with self.assertRaises(ValueError):
   create_catalog_item_version("matrices",original,"MAT-V3","Revisor C","Tentativa de sucessora duplicada")
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE matrices SET version_number=3 WHERE id=?",(successor,))
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE matrices SET supersedes_id=NULL WHERE id=?",(successor,))

 def test_compatibility_version_preserves_old_result_link(self):
  from agrointel.services import (
   create_lab_result_catalog_link,review_lab_result_catalog_link,
   create_analytical_compatibility_version,list_analytical_compatibility_versions,
   list_lab_result_catalog_links,create_catalog_item,set_catalog_item_status,
  )
  result=self._accepted_lab_result_for_catalog_test()
  compatibility=self._approved_compatibility_for_catalog_test()
  replacement_matrix=create_catalog_item("matrices","MAT-SUCCESSOR","Matriz sucessora")
  set_catalog_item_status("matrices",replacement_matrix,"approved","Revisor matriz","Matriz sucessora aprovada para teste")
  link=create_lab_result_catalog_link(self.org,result,compatibility,"Vínculo à versão original para teste")
  review_lab_result_catalog_link(self.org,link,True,"Revisor vínculo","Associação conferida no teste")
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE analytical_compatibilities SET status='draft',reviewer_label='Revisor',review_reason='Reabrir' WHERE id=?",(compatibility,))
  successor=create_analytical_compatibility_version(
   compatibility,"Revisor B","Revisão de critérios fictícios",
   changes={"conditions":"Condição revisada em teste","matrix_id":replacement_matrix}
  )
  versions=list_analytical_compatibility_versions(compatibility)
  self.assertEqual([row["id"] for row in versions],[compatibility,successor])
  self.assertEqual([row["id"] for row in list_analytical_compatibility_versions(successor)],[compatibility,successor])
  self.assertEqual(versions[0]["status"],"obsolete")
  self.assertEqual(versions[1]["status"],"draft")
  self.assertEqual(versions[1]["version_number"],2)
  self.assertEqual(versions[1]["supersedes_id"],compatibility)
  self.assertEqual(versions[1]["matrix_id"],replacement_matrix)
  old_link=list_lab_result_catalog_links(self.org,result)[0]
  self.assertEqual(old_link["compatibility_id"],compatibility)
  self.assertEqual(old_link["compatibility_version"],1)
  with self.assertRaises(ValueError):
   create_analytical_compatibility_version(compatibility,"Revisor C","Duplicação de versão")

 def test_draft_metadata_edits_require_and_preserve_audit(self):
  import json
  from agrointel.services import (
   create_catalog_item,update_catalog_item_metadata,
   list_catalog_item_metadata_reviews,set_catalog_item_status,
  )
  item=create_catalog_item("matrices","MAT-AUDIT","Matriz original",description="Descrição original")
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE matrices SET name='Alteração sem trilha' WHERE id=?",(item,))
  update_catalog_item_metadata(
   "matrices",item,{"name":"Matriz revisada","description":"Descrição revisada"},
   "Revisor de metadados","Correção de descrição em rascunho",
  )
  history=list_catalog_item_metadata_reviews("matrices",item)
  self.assertEqual(len(history),1)
  self.assertEqual(history[0]["reviewer_label"],"Revisor de metadados")
  self.assertEqual(history[0]["reason"],"Correção de descrição em rascunho")
  self.assertIn("Matriz original",history[0]["before_json"])
  self.assertIn("Matriz revisada",history[0]["after_json"])
  before=json.loads(history[0]["before_json"])
  after=json.loads(history[0]["after_json"])
  self.assertEqual(before["name"],"Matriz original")
  self.assertEqual(after["name"],"Matriz revisada")
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE catalog_item_metadata_reviews SET reason='fraude' WHERE id=?",(history[0]["id"],))
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("DELETE FROM catalog_item_metadata_reviews WHERE id=?",(history[0]["id"],))
  set_catalog_item_status("matrices",item,"under_review","Revisor","Início da revisão")
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE matrices SET name='Alteração após rascunho',reviewer_label='Revisor',review_reason='Razão' WHERE id=?",(item,))

 def test_compatibility_draft_metadata_edits_are_audited(self):
  from agrointel.services import (
   create_technical_source,create_catalog_item,create_analytical_method,
   create_analytical_compatibility,update_analytical_compatibility_metadata,
   list_catalog_item_metadata_reviews,
  )
  source=create_technical_source("Fonte fictícia para auditoria")
  matrix=create_catalog_item("matrices","MAT-COMP-AUD","Matriz")
  parameter=create_catalog_item("parameters","PAR-COMP-AUD","Parâmetro",dimension="mass_concentration")
  unit=create_catalog_item("measurement_units","UNIT-COMP-AUD","mg/L",dimension="mass_concentration",unit_name="miligrama por litro")
  method=create_analytical_method("MET-COMP-AUD","Método",source)
  compatibility=create_analytical_compatibility(matrix,parameter,method,unit,source_id=source)
  update_analytical_compatibility_metadata(
   compatibility,{"conditions":"Condição documentada para teste"},
   "Revisor compatibilidade","Complemento em rascunho",
  )
  history=list_catalog_item_metadata_reviews("analytical_compatibilities",compatibility)
  self.assertEqual(len(history),1)
  self.assertIn("Condição documentada",history[0]["after_json"])
  with self.assertRaises(Exception):
   with transaction() as db:
    db.execute("UPDATE analytical_compatibilities SET limitations='sem auditoria' WHERE id=?",(compatibility,))

 def test_suspended_compatibility_can_be_superseded_without_redecision(self):
  from agrointel.services import (
   create_technical_source,verify_technical_source,create_catalog_item,
   create_analytical_method,set_catalog_item_status,create_analytical_compatibility,
   review_analytical_compatibility,create_analytical_compatibility_version,
   list_analytical_compatibility_versions,
  )
  source=create_technical_source("Fonte fictícia de revisão")
  verify_technical_source(source,"verified","Revisor fonte","Fonte de teste verificada")
  matrix=create_catalog_item("matrices","MAT-REJ","Matriz")
  parameter=create_catalog_item("parameters","PAR-REJ","Parâmetro",dimension="dimensionless")
  unit=create_catalog_item("measurement_units","UNIT-REJ","1",dimension="dimensionless",unit_name="adimensional")
  method=create_analytical_method("MET-REJ","Método",source)
  for table,item in (("matrices",matrix),("parameters",parameter),("measurement_units",unit),("analytical_methods",method)):
   set_catalog_item_status(table,item,"approved","Revisor catálogo","Item de teste conferido")
  compatibility=create_analytical_compatibility(matrix,parameter,method,unit,source_id=source)
  review_analytical_compatibility(compatibility,False,"Revisor compatibilidade","Compatibilidade suspensa no teste")
  successor=create_analytical_compatibility_version(
   compatibility,"Revisor de versão","Nova avaliação após suspensão",
   changes={"conditions":"Condições revistas"},
  )
  versions=list_analytical_compatibility_versions(successor)
  self.assertEqual([row["id"] for row in versions],[compatibility,successor])
  self.assertEqual(versions[0]["status"],"obsolete")
  self.assertEqual(versions[1]["status"],"draft")
  self.assertEqual(versions[1]["version_number"],2)

 def test_catalog_audit_json_export_contains_all_event_families(self):
  import json
  from agrointel.services import (
   create_technical_source,verify_technical_source,create_catalog_item,
   create_analytical_method,set_catalog_item_status,create_analytical_compatibility,
   review_analytical_compatibility,update_catalog_item_metadata,export_catalog_audit_history_json,
  )
  source=create_technical_source("Fonte fictícia para exportação")
  verify_technical_source(source,"under_review","Revisor A","Recebimento para conferência")
  verify_technical_source(source,"verified","Revisor B","Conferência documental concluída")
  matrix=create_catalog_item("matrices","MAT-EXPORT","Matriz inicial")
  update_catalog_item_metadata(
   "matrices",matrix,{"name":"Matriz revisada"},
   "Revisor C","Correção de nome em rascunho",
  )
  set_catalog_item_status("matrices",matrix,"under_review","Revisor D","Encaminhamento para avaliação")
  set_catalog_item_status("matrices",matrix,"approved","Revisor E","Aprovação fictícia para exportação")
  parameter=create_catalog_item("parameters","PAR-EXPORT","Parâmetro",dimension="dimensionless")
  unit=create_catalog_item("measurement_units","UNIT-EXPORT","1",dimension="dimensionless",unit_name="adimensional")
  method=create_analytical_method("MET-EXPORT","Método",source)
  for table,item in (("parameters",parameter),("measurement_units",unit),("analytical_methods",method)):
   set_catalog_item_status(table,item,"approved","Revisor F","Aprovação fictícia para exportação")
  compatibility=create_analytical_compatibility(matrix,parameter,method,unit,source_id=source)
  review_analytical_compatibility(compatibility,False,"Revisor G","Suspensão fictícia para exportação")
  exported=json.loads(export_catalog_audit_history_json())
  self.assertEqual(exported["format"],"agrointel-catalog-audit")
  event_types={event["event_type"] for event in exported["events"]}
  self.assertTrue({"technical_source_review","catalog_item_metadata_edit","catalog_item_status_review","compatibility_status_review"}.issubset(event_types))
  self.assertTrue(any(event.get("before_json") for event in exported["events"]))

 def test_verified_source_cannot_be_downgraded_while_approved_method_depends_on_it(self):
  from agrointel.services import (
   create_technical_source,verify_technical_source,create_analytical_method,
   set_catalog_item_status,
  )
  source=create_technical_source("Fonte fictícia com dependência")
  verify_technical_source(source,"verified","Revisor A","Fonte conferida para teste")
  method=create_analytical_method("MET-SOURCE-DEPEND","Método fictício",source)
  set_catalog_item_status("analytical_methods",method,"approved","Revisor B","Método aprovado para teste")
  with self.assertRaises(Exception):
   verify_technical_source(source,"under_review","Revisor C","Tentativa de invalidar fonte em uso")
  set_catalog_item_status("analytical_methods",method,"suspended","Revisor D","Suspensão do método dependente")
  verify_technical_source(source,"under_review","Revisor E","Fonte retirada de uso após suspensão")

 def test_parameter_unit_and_method_successor_versions(self):
  from agrointel.services import (
   create_technical_source,verify_technical_source,create_catalog_item,
   create_analytical_method,set_catalog_item_status,create_catalog_item_version,
   list_catalog_item_versions,
  )
  source=create_technical_source("Fonte fictícia para sucessoras")
  verify_technical_source(source,"verified","Revisor fonte","Fonte verificada para teste")
  replacement_source=create_technical_source("Fonte fictícia sucessora")
  verify_technical_source(replacement_source,"verified","Revisor fonte","Nova fonte verificada para teste")
  parameter=create_catalog_item("parameters","PAR-V1","Parâmetro original",dimension="mass_concentration")
  unit=create_catalog_item("measurement_units","UNIT-V1","mg/L",dimension="mass_concentration",unit_name="miligrama por litro")
  method=create_analytical_method("MET-V1","Método original",source)
  for table,item in (("parameters",parameter),("measurement_units",unit),("analytical_methods",method)):
   set_catalog_item_status(table,item,"approved","Revisor A","Item aprovado para sucessão")
  successor_parameter=create_catalog_item_version(
   "parameters",parameter,"PAR-V2","Revisor B","Nova versão de parâmetro",
   changes={"preferred_name":"Parâmetro atualizado","dimension":"molar_concentration"},
  )
  successor_unit=create_catalog_item_version(
   "measurement_units",unit,"UNIT-V2","Revisor B","Nova versão de unidade",
   changes={"symbol":"g/L","name":"grama por litro","dimension":"mass_concentration","definition":"Unidade de concentração em massa"},
  )
  successor_method=create_catalog_item_version(
   "analytical_methods",method,"MET-V2","Revisor B","Nova versão de método",
   changes={"name":"Método atualizado","source_id":replacement_source},
  )
  for table,original,successor in (
   ("parameters",parameter,successor_parameter),
   ("measurement_units",unit,successor_unit),
   ("analytical_methods",method,successor_method),
  ):
   lineage=list_catalog_item_versions(table,successor)
   self.assertEqual([row["id"] for row in lineage],[original,successor])
   self.assertEqual(lineage[1]["version_number"],2)
   self.assertEqual(lineage[1]["supersedes_id"],original)
   if table=="parameters":
    self.assertEqual(lineage[1]["dimension"],"molar_concentration")
   if table=="measurement_units":
    self.assertEqual(lineage[1]["definition"],"Unidade de concentração em massa")
   if table=="analytical_methods":
    self.assertEqual(lineage[1]["source_id"],replacement_source)

if __name__=="__main__": unittest.main()
