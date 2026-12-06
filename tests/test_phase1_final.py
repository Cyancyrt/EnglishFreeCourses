import unittest, tempfile, sqlite3, pathlib, json, csv, wave, hashlib, gzip, shutil
import collect, port_data, governance, export_app, import_open_items
ROOT=collect.ROOT
class GovernanceTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.p=pathlib.Path(self.tmp.name);self.db=sqlite3.connect(':memory:');collect.setup(self.db)
  self.src={'id':'fixture','name':'Fixture','kind':'vocabulary','license':'CC0-1.0','landing':'https://example.invalid','notes':''};self.f=self.p/'data.csv';self.f.write_text('word,meaning\nriver,stream\n');collect.ingest(self.db,self.src,self.f);port_data.rebuild(self.db);self.id=self.db.execute('select id from content').fetchone()[0]
 def tearDown(self):self.db.close();self.tmp.cleanup()
 def approve(self,t,id):
  for dim in ('rights','pedagogy'):governance.decide(self.db,t,id,dim,'approved','fixture reviewer '+dim,'synthetic test evidence')
 def count(self,table):return self.db.execute('select count(*) from '+table).fetchone()[0]
 def test_two_independent_gates(self):
  governance.decide(self.db,'raw',self.id,'rights','approved','R','E');self.assertEqual(self.count('reviewed_content'),0)
  governance.decide(self.db,'raw',self.id,'pedagogy','approved','P','E');self.assertEqual(self.count('reviewed_content'),1)
  governance.decide(self.db,'raw',self.id,'rights','rejected','R','revoked');self.assertEqual(self.count('reviewed_content'),0);self.assertEqual(self.count('review_events'),3)
 def test_reimport_and_rebuild_preserve(self):
  self.approve('raw',self.id);collect.ingest(self.db,self.src,self.f);port_data.rebuild(self.db);self.assertEqual(self.count('reviewed_content'),1);self.assertEqual(self.count('review_events'),2)
 def test_metadata_change_invalidates(self):
  self.approve('raw',self.id);self.src['notes']='changed rights statement';collect.ingest(self.db,self.src,self.f);self.assertEqual(self.count('reviewed_content'),0);port_data.rebuild(self.db);self.assertEqual(self.count('reviewed_content'),0);self.assertEqual(self.count('review_events'),2)
 def test_bad_refresh_preserves(self):
  self.approve('raw',self.id);self.f.write_text('word,meaning\nnew,value\nbroken\n');self.assertRaises(ValueError,collect.ingest,self.db,self.src,self.f);self.assertEqual(self.count('reviewed_content'),1)
 def test_nc_blocked(self):
  self.src['license']='CC-BY-NC-4.0';collect.ingest(self.db,self.src,self.f);port_data.rebuild(self.db);self.assertRaises(ValueError,governance.decide,self.db,'raw',self.id,'rights','approved','R','E')
 def test_no_blank_evidence(self):self.assertRaises(ValueError,governance.decide,self.db,'raw',self.id,'rights','approved','R',' ')
 def test_stimulus_review_dependency(self):
  q='question-013';s='passage-001';self.approve('draft',q);self.assertEqual(self.count('reviewed_drafts'),0);self.approve('draft',s);self.assertEqual(self.count('reviewed_drafts'),2)
  with self.db:self.db.execute("update draft_items set payload_json=json_set(payload_json,'$.text','changed') where id=?",(s,))
  self.assertEqual(self.count('reviewed_drafts'),0);self.approve('draft',s);self.assertEqual(self.count('reviewed_drafts'),1)
 def test_draft_rebuild_preserves(self):
  self.approve('draft','lesson-001');port_data.rebuild(self.db);self.assertEqual(self.count('reviewed_drafts'),1)
 def test_xml_entity_rejected(self):
  p=self.p/'bad.gz';p.write_bytes(gzip.compress(b'<!DOCTYPE x [<!ENTITY a "attack">]><x>&a;</x>'));self.src['kind']='lexical';self.assertRaises(ValueError,list_wrapper,self.src,p)
 def test_mixed_rights_manifest(self):
  m=self.p/'items.json';r={'source_id':'voa','item_id':'fixture','kind':'passage','license':'Public-Domain','source_url':'https://example.invalid/item','rights_evidence_url':'https://example.invalid/rights','attribution':'Fixture only','title':'Test passage','text':'A fabricated test passage.'};m.write_text(json.dumps([r]));self.assertEqual(import_open_items.import_items(self.db,m),1);port_data.rebuild(self.db);self.assertEqual(self.count('reviewed_content'),0);self.approve('raw','voa:fixture');self.assertEqual(self.count('reviewed_content'),1);r['license']='CC-BY-NC-4.0';m.write_text(json.dumps([r]));self.assertRaises(ValueError,import_open_items.import_items,self.db,m)
 def test_export_split(self):
  self.approve('draft','question-001');self.approve('draft','transcript-001');result=export_app.export(self.db,self.p/'export');self.assertEqual(result['items'],2);pub=json.loads((self.p/'export/learner.json').read_text());priv=json.loads((self.p/'export/server_private.json').read_text());self.assertNotIn('answer_index',pub['items'][0]['payload']);self.assertNotIn('text',pub['items'][1]['payload']);self.assertEqual(len(priv['answers']),1);self.assertEqual(len(priv['transcripts']),1)
 def test_media_tamper(self):
  p=json.loads(self.db.execute("select payload_json from draft_items where id='transcript-001'").fetchone()[0]);p['audio_sha256']='0'*64;self.assertRaises(ValueError,export_app.checked_audio,p)
 def test_audio_path_escape(self):
  self.assertRaises(ValueError,export_app.checked_audio,{'audio_path':'../outside.wav','audio_sha256':'x'})
 def test_export_preview_requires_explicit(self):
  self.assertEqual(export_app.export(self.db,self.p/'approved')['items'],0);self.assertEqual(export_app.export(self.db,self.p/'preview',True)['items'],423)
 def test_review_history_survives_removal(self):
  self.approve('raw',self.id);self.f.write_text('word,meaning\nnew,meaning\n');collect.ingest(self.db,self.src,self.f);port_data.rebuild(self.db);self.assertEqual(self.count('review_events'),2);self.assertEqual(self.count('reviewed_content'),0)
def list_wrapper(source,p):return list(collect.records(source,p))
class ReleaseTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.db=sqlite3.connect('file:'+str(ROOT/'output/content.sqlite')+'?mode=ro',uri=True)
 @classmethod
 def tearDownClass(cls):cls.db.close()
 def test_targets(self):
  self.assertEqual(dict(self.db.execute("select kind,count(*) from draft_items where id not like 'p3-%' and id not like 'p4-%' and id not like 'p5-%' and id not like 'p6-%' and id not like 'p7-%' group by kind")),{'lesson':30,'passage':30,'prompt':30,'question':303,'transcript':30});self.assertEqual(self.db.execute('select count(*) from starter_words').fetchone()[0],1000)
 def test_audio_real_files(self):
  for raw, in self.db.execute("select payload_json from draft_items where kind='transcript'"):
   p=json.loads(raw);export_app.checked_audio(p);self.assertIn('synthetic',p['audio_origin'])
 def test_no_release_approvals(self):self.assertEqual(self.db.execute('select count(*) from review_events').fetchone()[0],0);self.assertEqual(self.db.execute('select count(*) from reviewed_drafts').fetchone()[0],0)
 def test_local_acquisition_history(self):self.assertEqual(dict(self.db.execute('select source_id,rows from acquisition_history')),{'cmudict':135166,'textblob_pos':94118})
 def test_preserve_legacy_ids(self):
  ids={x['id'] for x in json.loads((ROOT/'data/draft_items_v011.json').read_text())};self.assertTrue(ids.issubset({r[0] for r in self.db.execute('select id from draft_items')}))
 def test_all_release_drafts_valid(self):port_data.validate_items(json.loads((ROOT/'data/draft_items.json').read_text()))
 def test_preview_secrets_not_in_public(self):
  d=json.loads((ROOT/'output/preview/learner.json').read_text());self.assertEqual(d['mode'],'draft_preview')
  for item in d['items']:
   if item['kind']=='question':self.assertNotIn('answer_index',item['payload']);self.assertNotIn('explanation',item['payload'])
   if item['kind']=='transcript':self.assertNotIn('text',item['payload'])
if __name__=='__main__':unittest.main()
