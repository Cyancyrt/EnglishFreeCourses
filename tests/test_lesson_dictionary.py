import gzip,json,sqlite3,tempfile,unittest
from pathlib import Path
from contextlib import closing
from fastapi.testclient import TestClient
from englishpro.app import create_app
from englishpro.core import ROOT
from englishpro.lesson_plus import GUIDES,guide
from englishpro.dictionary import search
from build_dictionary import build

FIXTURE=b'''<?xml version="1.0"?><LexicalResource><Lexicon id="fixture"><LexicalEntry id="e1"><Lemma writtenForm="sample" partOfSpeech="n"/><Sense id="s1" synset="fixture-n"/></LexicalEntry><LexicalEntry id="e2"><Lemma writtenForm="specimen" partOfSpeech="n"/><Sense id="s2" synset="fixture-n"/></LexicalEntry><Synset id="fixture-n" partOfSpeech="n"><Definition>A representative piece.</Definition><Example>A sample of fabric.</Example></Synset></Lexicon></LexicalResource>'''
class LessonDictionaryTests(unittest.TestCase):
    def test_all_lessons_covered(self):
        with closing(sqlite3.connect(ROOT/'output/content.sqlite')) as db:
            rows=db.execute("select id,payload_json from draft_items where kind='lesson'").fetchall()
        self.assertEqual(len(GUIDES),63);self.assertEqual(set(GUIDES),{x[0] for x in rows})
        for ident,p in rows:
            obj={'id':ident,'kind':'lesson','payload':json.loads(p)};g=guide(obj,'preview');self.assertIsNotNone(g,ident);self.assertEqual(len(g['examples']),3);self.assertTrue(g['check'] and g['answer']);self.assertIsNone(guide(obj,'approved'))
    def test_custom_revision_not_shadowed(self):
        g=GUIDES['lesson-001'];self.assertIsNone(guide({'id':'lesson-001','kind':'lesson','payload':{'title':g['title'],'body':'Teacher custom revision'}},'preview'))
    def test_parser_fixture_and_synonyms(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);db=root/'test.sqlite';xml=root/'fixture.xml.gz'
            with closing(sqlite3.connect(db)) as c, c:
                c.executescript("CREATE TABLE content(id TEXT,kind TEXT,payload_json TEXT);CREATE TABLE learning_catalog(content_id TEXT,lookup_key TEXT);INSERT INTO content VALUES('a','pronunciation','{\"arpabet\":\"S AE1 M P AH0 L\"}');INSERT INTO learning_catalog VALUES('a','sample');")
            xml.write_bytes(gzip.compress(FIXTURE));report=build(db,xml,1,2);self.assertEqual(report['defined_words'],2)
            result=search(db,'preview','SAMPLE');self.assertEqual(result['items'][0]['senses'][0]['definition'],'A representative piece.');self.assertEqual(result['items'][0]['senses'][0]['synonyms'],'specimen');self.assertEqual(json.loads(result['items'][0]['senses'][0]['examples']),['A sample of fabric.']);self.assertEqual(result['items'][0]['pronunciations'],['S AE1 M P AH0 L']);self.assertEqual(search(db,'preview','',0,1,True)['total'],2);self.assertEqual(search(db,'approved','sample')['total'],0)
            # An insufficient re-import must not erase working data.
            with self.assertRaises(ValueError):build(db,xml,1,3)
            self.assertEqual(search(db,'preview','sample')['defined_words'],2)
            xml.write_bytes(gzip.compress(b'<!DOCTYPE x [<!ENTITY x "bad">]><x/>'))
            with self.assertRaises(ValueError):build(db,xml,1,1)
    def test_real_index_and_api_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            app=create_app(app_db=Path(tmp)/'app.sqlite',mode='preview')
            with TestClient(app) as c:
                self.assertEqual(c.get('/api/dictionary').status_code,401)
                self.assertEqual(c.post('/api/register',headers={'X-EnglishPro':'1'},json={'username':'lexicaltest','display_name':'Lexical test','password':'long-password-123'}).status_code,201)
                d=c.get('/api/dictionary',params={'q':'analysis'}).json();self.assertGreaterEqual(d['words'],100000);self.assertTrue(any(x['word']=='analysis' and x['pronunciations'] for x in d['items']));self.assertEqual(c.get('/api/dictionary?limit=49').status_code,422);self.assertIn('lesson_guide',c.get('/api/catalog/lesson-001').json());self.assertNotIn('lesson_guide',c.get('/api/catalog/question-001').json());self.assertEqual(c.get('/api/vocabulary').json()['total'],1000)
    def test_local_no_fabricated_definitions(self):
        d=search(ROOT/'output/content.sqlite','preview','analysis');self.assertTrue(d['items']);self.assertGreaterEqual(d['words'],100000)
        if d['status']=='local_forms_only':self.assertEqual(d['defined_words'],0);self.assertEqual(d['items'][0]['senses'],[])
        else:self.assertGreaterEqual(d['defined_words'],100000)
