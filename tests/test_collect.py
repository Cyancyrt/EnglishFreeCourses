import unittest, tempfile, pathlib, sqlite3, csv, bz2, gzip, json
import collect
class ImportTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.path=pathlib.Path(self.tmp.name);self.db=sqlite3.connect(':memory:');collect.setup(self.db)
  self.src={'id':'fixture','kind':'vocabulary','name':'Fixture','landing':'https://example.invalid','license':'CC0-1.0','notes':''}
 def tearDown(self):self.db.close();self.tmp.cleanup()
 def test_csv_dedup_and_reimport(self):
  f=self.path/'x.csv';f.write_text('word,meaning\nword,meaning\nriver,stream\nriver,stream\n')
  self.assertEqual(collect.ingest(self.db,self.src,f),(3,2));self.assertEqual(collect.ingest(self.db,self.src,f),(3,2))
  self.assertEqual(self.db.execute('SELECT count(*) FROM content').fetchone()[0],2)
 def test_transaction_rollback(self):
  f=self.path/'x.csv';f.write_text('word,meaning\na,b\n');collect.ingest(self.db,self.src,f)
  f.write_text('word,meaning\nc,d\ne\n')
  with self.assertRaises(ValueError):collect.ingest(self.db,self.src,f)
  self.assertEqual(json.loads(self.db.execute('SELECT payload_json FROM content').fetchone()[0]),{'word':'a','meaning':'b'})
 def test_tatoeba(self):
  f=self.path/'x.bz2';f.write_bytes(bz2.compress(b'123\teng\tThis is a sample.\n'));self.src['kind']='sentence'
  self.assertEqual(collect.ingest(self.db,self.src,f),(1,1));self.assertTrue(self.db.execute('SELECT source_url FROM content').fetchone()[0].endswith('/123'))
 def test_wordnet(self):
  f=self.path/'x.gz';f.write_bytes(gzip.compress(b'<LexicalResource><Lexicon><LexicalEntry id="l1"><Lemma writtenForm="word"/></LexicalEntry><Synset id="s1"><Definition>sample</Definition></Synset></Lexicon></LexicalResource>'));self.src['kind']='lexical'
  self.assertEqual(collect.ingest(self.db,self.src,f),(2,2));self.assertEqual(self.db.execute('SELECT count(*) FROM content WHERE status="needs_content_review"').fetchone()[0],2)
 def test_empty_import_rejected(self):
  f=self.path/'x.csv';f.write_text('a,b\n');self.assertRaises(ValueError,collect.ingest,self.db,self.src,f)
 def test_local_manifest(self):
  m=json.loads((collect.ROOT/'data/local_manifest.json').read_text());self.assertEqual(collect.digest(collect.ROOT/'data/pronunciation.csv'),m['sha256'])
  self.assertTrue((collect.ROOT/'licenses/CMUdict.txt').exists())
if __name__=='__main__':unittest.main()
