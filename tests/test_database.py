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
 def test_active_field_options_distinguish_same_code_across_properties(self):
  from agrointel.services import active_fields,field_option_label
  p1=create_property(self.org,"Fazenda Norte")
  p2=create_property(self.org,"Fazenda Sul")
  create_field(self.org,p1,"T1")
  create_field(self.org,p2,"T1")
  fields=active_fields(self.org)
  options=[field_option_label(row) for row in fields]
  self.assertEqual(len(options),2)
  self.assertEqual(len(set(options)),2)
  self.assertTrue(any("Fazenda Norte" in option for option in options))
  self.assertTrue(any("Fazenda Sul" in option for option in options))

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
  review_report_sample(self.org,report,sample,True,"Responsável fictício")
  result=add_lab_result(self.org,report,sample,"Fósforo (P)","12,5","mg/dm³")
  review_lab_result(self.org,result,"accepted",reviewer_label="Responsável fictício")
  close_report_review(self.org,report,True,"Conferência fictícia",reviewer_label="Responsável fictício")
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
  review_report_sample(self.org,report,sample,True,"Responsável fictício")
  add_lab_result(self.org,report,sample,"pH","5,4")
  with self.assertRaises(Exception):
   with transaction() as db: db.execute("UPDATE report_samples SET link_status='rejected' WHERE report_id=? AND sample_id=?",(report,sample))
  with self.assertRaises(Exception):
   with transaction() as db: db.execute("DELETE FROM report_samples WHERE report_id=? AND sample_id=?",(report,sample))
  with self.assertRaises(Exception):
   with transaction() as db: db.execute("UPDATE lab_results SET sample_id=NULL WHERE report_id=?",(report,))
  with self.assertRaises(Exception):
   with transaction() as db: db.execute("UPDATE report_samples SET sample_id=? WHERE report_id=?",(other_sample_id,report))
 def test_schema_version_seventeen(self):
  with transaction() as db:
   self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0],17)

 def test_rejected_sample_link_cannot_make_report_accepted(self):
  from agrointel.services import create_report,link_report_sample,review_report_sample,close_report_review,list_reports
  sample=create_sample(self.org,"AM-REJEITADA")
  report=create_report(self.org,"LAUDO-AM-REJEITADA")
  link_report_sample(self.org,report,sample,"PONTO DIVERGENTE")
  review_report_sample(self.org,report,sample,False,"Responsável fictício")
  with self.assertRaises(ValueError):
   close_report_review(self.org,report,True,"Vínculo rejeitado")
  close_report_review(self.org,report,False,"Laudo rejeitado após divergência de identificação",reviewer_label="Responsável fictício")
  self.assertEqual(list_reports(self.org)[0]["status"],"rejected")

 def test_closed_report_cannot_receive_new_results_or_links(self):
  from agrointel.services import create_report,close_report_review,link_report_sample,add_lab_result
  sample=create_sample(self.org,"AM-LAUDO-FECHADO")
  report=create_report(self.org,"LAUDO-FECHADO")
  close_report_review(self.org,report,False,"Encerrado para teste",reviewer_label="Responsável fictício")
  with self.assertRaises(ValueError):
   link_report_sample(self.org,report,sample,"PONTO 1")
  with self.assertRaises(ValueError):
   add_lab_result(self.org,report,sample,"pH","5,2")


 def test_technical_source_verification_requires_reviewer_and_preserves_history(self):
  from agrointel.services import create_technical_source,verify_technical_source,list_technical_source_reviews
  source=create_technical_source("Fonte auditável de teste")
  with self.assertRaises(ValueError):
   verify_technical_source(source,"verified","","")
  first=verify_technical_source(source,"under_review","Revisor A","Documentação recebida para análise")
  second=verify_technical_source(source,"verified","Revisor B","Metadados e método conferidos")
  rows=list_technical_source_reviews(source)
  self.assertEqual({row["id"] for row in rows},{first,second})
  self.assertEqual({row["reviewer_label"] for row in rows},{"Revisor A","Revisor B"})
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
  set_catalog_item_status("analytical_methods",method,"under_review","Revisor teste","Encaminhado")
  with self.assertRaises(ValueError):
   set_catalog_item_status("analytical_methods",method,"approved","Revisor teste","Aprovação")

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
   review_analytical_compatibility(compatibility,True,"Revisor teste","Conferência da compatibilidade")
  for table,item in (("matrices",matrix),("parameters",parameter),("measurement_units",unit),("analytical_methods",method)):
   set_catalog_item_status(table,item,"under_review","Revisor teste","Encaminhado para revisão")
   set_catalog_item_status(table,item,"approved","Revisor teste","Aprovado após conferência")
  review_analytical_compatibility(compatibility,True,"Revisor teste","Compatibilidade aprovada após revisão")
  with transaction() as db:
   self.assertEqual(db.execute("SELECT status FROM analytical_compatibilities WHERE id=?",(compatibility,)).fetchone()[0],"approved")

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
   set_catalog_item_status(table,item,"under_review","Revisor teste","Encaminhado para revisão")
   set_catalog_item_status(table,item,"approved","Revisor teste","Aprovado após conferência")
  with self.assertRaises(ValueError):
   review_analytical_compatibility(compatibility,True,"Revisor teste","Compatibilidade aprovada após revisão")

 def _accepted_lab_result_for_catalog_test(self, original_value="5,4"):
  from agrointel.services import (create_report,link_report_sample,review_report_sample,
   add_lab_result,review_lab_result,close_report_review)
  sample=create_sample(self.org,"AM-CATALOG-LINK")
  report=create_report(self.org,"LAUDO-CATALOG-LINK")
  link_report_sample(self.org,report,sample,"PONTO 1")
  review_report_sample(self.org,report,sample,True,"Responsável fictício")
  result=add_lab_result(self.org,report,sample,"pH",original_value,"unidade fictícia")
  review_lab_result(self.org,result,"accepted",reviewer_label="Responsável fictício")
  close_report_review(self.org,report,True,"Conferência de teste",reviewer_label="Responsável fictício")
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
   set_catalog_item_status(table,item,"under_review","Revisor teste","Encaminhado para revisão")
   set_catalog_item_status(table,item,"approved","Revisor teste","Aprovado após conferência")
  compatibility=create_analytical_compatibility(matrix,parameter,method,unit,source_id=source)
  review_analytical_compatibility(compatibility,True,"Revisor catálogo","Compatibilidade aprovada após revisão")
  return compatibility

 def test_result_catalog_link_requires_accepted_result_and_approved_compatibility(self):
  from agrointel.services import (create_report,link_report_sample,review_report_sample,
   add_lab_result,create_lab_result_catalog_link)
  sample=create_sample(self.org,"AM-CATALOG-PENDING")
  report=create_report(self.org,"LAUDO-CATALOG-PENDING")
  link_report_sample(self.org,report,sample,"PONTO 1")
  review_report_sample(self.org,report,sample,True,"Responsável fictício")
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
  review_report_sample(self.org,report,sample,True,"Responsável fictício")
  result=add_lab_result(self.org,report,sample,"pH","5,4","1")
  review_lab_result(self.org,result,"accepted",reviewer_label="Responsável fictício"); close_report_review(self.org,report,True,"Teste",reviewer_label="Responsável fictício")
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
  result=self._accepted_lab_result_for_catalog_test("1.234,5")
  compatibility=self._approved_compatibility_for_catalog_test()
  link=create_lab_result_catalog_link(self.org,result,compatibility,"Teste numérico")
  review_lab_result_catalog_link(self.org,link,True,"Revisor do vínculo")
  with self.assertRaises(ValueError):
   create_lab_result_normalization(self.org,result,link,"Formato numérico ambíguo")

 def test_numeric_parser_blocks_thousands_ambiguity_and_detection_limits(self):
  from agrointel.services import _parse_decimal_result
  for raw in ("1.234", "12.345", "<0,1", "≤0,1"):
   with self.subTest(raw=raw):
    with self.assertRaises(ValueError):
     _parse_decimal_result(raw)

if __name__=="__main__": unittest.main()
