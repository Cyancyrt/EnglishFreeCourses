import unittest, tempfile, pathlib, sqlite3, json, bz2
import collect, port_data
class ContinuationTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.p=pathlib.Path(self.tmp.name);self.db=sqlite3.connect(':memory:');collect.setup(self.db)
  self.s={'id':'fixture','kind':'vocabulary','name':'Fixture','landing':'https://example.invalid','license':'CC0-1.0','notes':'','required_columns':['word','meaning']}
 def tearDown(self):self.db.close();self.tmp.cleanup()
 def test_expected_headers(self):
  p=self.p/'x.csv';p.write_text('unexpected,heading\na,b\n');self.assertRaises(ValueError,collect.ingest,self.db,self.s,p)
 def test_blank_key(self):
  p=self.p/'x.csv';p.write_text('word,meaning\n,definition\n');self.assertRaises(ValueError,collect.ingest,self.db,self.s,p)
 def test_duplicate_header(self):
  p=self.p/'x.csv';p.write_text('word,word,meaning\na,b,c\n');self.assertRaises(ValueError,collect.ingest,self.db,self.s,p)
 def test_conflicting_sentence_id(self):
  p=self.p/'x.bz2';p.write_bytes(bz2.compress(b'1\teng\tOne.\n1\teng\tTwo.\n'));self.s['kind']='sentence';self.assertRaises(ValueError,collect.ingest,self.db,self.s,p);self.assertEqual(self.db.execute('select count(*) from content').fetchone()[0],0)
 def test_pos_parser(self):
  p=self.p/'x.txt';p.write_text(';;; notice\nrun VB\nrun NN\nrun NN\n');self.s['kind']='pos_lexicon';self.assertEqual(collect.ingest(self.db,self.s,p),(3,2))
 def test_catalog_pending_and_cefr(self):
  p=self.p/'x.csv';p.write_text('word,meaning,level\nriver,stream,A2\nstream,water,invalid\n');collect.ingest(self.db,self.s,p);report=port_data.rebuild(self.db);self.assertEqual(report['catalog_rows'],2);self.assertEqual(report['approved'],0);self.assertEqual(self.db.execute("SELECT cefr FROM learning_catalog WHERE lookup_key='river'").fetchone()[0],'A2');self.assertIsNone(self.db.execute("SELECT cefr FROM learning_catalog WHERE lookup_key='stream'").fetchone()[0])
 def test_normalization(self):self.assertEqual(port_data.norm('  Café  '),'café')
class ActualDatabaseTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.db=sqlite3.connect('file:'+str(collect.ROOT/'output/content.sqlite')+'?mode=ro',uri=True)
 @classmethod
 def tearDownClass(cls):cls.db.close()
 def test_baseline_preserved(self):self.assertEqual(self.db.execute("select count(*) from content where source_id='cmudict'").fetchone()[0],135166)
 def test_actual_pos(self):self.assertEqual(self.db.execute("select count(*) from content where source_id='textblob_pos'").fetchone()[0],94118)
 def test_complete_catalog(self):self.assertEqual(self.db.execute('select count(*) from learning_catalog').fetchone()[0],self.db.execute('select count(*) from content').fetchone()[0])
 def test_no_approved(self):self.assertEqual(self.db.execute('select count(*) from reviewed_content').fetchone()[0],0)
 def test_stimulus_references(self):
  data={k:json.loads(v) for k,v in self.db.execute('select id,payload_json from draft_items')}
  for key,p in data.items():
   if key.startswith('question-') and p['stimulus_id']:self.assertIn(p['stimulus_id'],data)
 def test_integrity(self):self.assertEqual(self.db.execute('pragma integrity_check').fetchone()[0],'ok');self.assertEqual(self.db.execute('pragma foreign_key_check').fetchall(),[])
