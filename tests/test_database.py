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
if __name__=="__main__": unittest.main()
