import gzip,hashlib,json,sqlite3,tempfile,unittest,wave
from pathlib import Path
from contextlib import closing
from fastapi.testclient import TestClient
from englishpro.pronunciation import to_ipa,ipa_variants,audio_path
from englishpro.word_enrichment import enrichment,SUPPLEMENTS
from englishpro.vocab_guide import notes
from englishpro.dictionary import search
from englishpro.catalog import Catalog
from englishpro.core import ROOT
from englishpro.app import create_app
from build_dictionary import build

class PronunciationTests(unittest.TestCase):
    def test_ipa(self):
        for raw,expected in [('AH0 N','/ən/'),('HH AH0 L OW1','/həˈloʊ/'),('AE1 P AH0 L','/ˈæpəl/'),('B Y UW1 T AH0 F AH0 L','/ˈbjutəfəl/'),('K AH0 M P Y UW1 T ER0','/kəmˈpjutɚ/'),('EH2 JH AH0 K EY1 SH AH0 N','/ˌɛdʒəˈkeɪʃən/'),('B AE1 NG K','/bæŋk/')]:self.assertEqual(to_ipa(raw),expected)
        self.assertIsNone(to_ipa('INVALID'));self.assertIsNone(to_ipa('AH N'));self.assertEqual(ipa_variants(['AH0 N','AH0 N','INVALID']),['/ən/'])
    def test_raw_pronunciation_preserved(self):
        p=ROOT/'output/content.sqlite';a=search(p,'preview','analysis')['items'][0];self.assertTrue(a['pronunciations']);self.assertTrue(a['ipa']);self.assertIn('analytical',a['word_family'])
        v=Catalog(p,'preview').vocabulary('analysis')['items'][0];self.assertEqual(v['ipa'],a['ipa']);self.assertTrue(any(x['payload'].get('arpabet') for x in v['entries']))
    def test_curated_sense_links(self):
        for w,m,*_ in SUPPLEMENTS:self.assertTrue(any(x['meaning'].startswith(m) for x in notes(w)),(w,m))
        self.assertIn('riverbank',next(x['synonyms'] for x in enrichment('bank')['usage'] if x['meaning_prefix']=='tepi'))
        self.assertEqual(enrichment('unlisted-nonsense-word'),{'word_family':[],'usage':[]})
    def test_import_actual_sense_relations(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);db=d/'test.sqlite';xml=d/'fixture.xml.gz'
            with closing(sqlite3.connect(db)) as c,c:c.executescript('CREATE TABLE content(id TEXT,kind TEXT,payload_json TEXT);CREATE TABLE learning_catalog(content_id TEXT,lookup_key TEXT);')
            xml.write_bytes(gzip.compress(b'''<LexicalResource><Lexicon><LexicalEntry><Lemma writtenForm="clear"/><Sense id="s1" synset="n1"><SenseRelation relType="antonym" target="s2"/><SenseRelation relType="derivation" target="s3"/><SenseRelation relType="derivation" target="missing"/></Sense></LexicalEntry><LexicalEntry><Lemma writtenForm="unclear"/><Sense id="s2" synset="n2"/></LexicalEntry><LexicalEntry><Lemma writtenForm="clarity"/><Sense id="s3" synset="n3"/></LexicalEntry><Synset id="n1" partOfSpeech="a"><Definition>Easy to understand.</Definition></Synset><Synset id="n2" partOfSpeech="a"><Definition>Not easy to understand.</Definition></Synset><Synset id="n3" partOfSpeech="n"><Definition>The quality of being clear.</Definition></Synset></Lexicon></LexicalResource>'''))
            build(db,xml,1,3);s=search(db,'preview','clear')['items'][0]['senses'][0];self.assertEqual(s['antonyms'],['unclear']);self.assertEqual(s['derivations'],['clarity'])
    def test_audio_and_auth(self):
        path=audio_path('analysis');self.assertIsNotNone(path);self.assertEqual(audio_path('ANALYSIS'),path);self.assertIsNone(audio_path('../../anything'))
        with wave.open(str(path),'rb') as f:self.assertGreater(f.getnframes(),0)
        with tempfile.TemporaryDirectory() as t, TestClient(create_app(app_db=Path(t)/'app.sqlite',mode='preview')) as c:
            self.assertEqual(c.get('/api/pronunciation?word=analysis').status_code,401)
            self.assertEqual(c.post('/api/register',headers={'X-EnglishPro':'1'},json={'username':'sounduser','display_name':'Sound User','password':'long-password-123'}).status_code,201)
            r=c.get('/api/pronunciation?word=analysis',headers={'Range':'bytes=0-43'});self.assertEqual(r.status_code,206);self.assertEqual(r.content[:4],b'RIFF');self.assertEqual(c.get('/api/pronunciation?word=unknownzzzz').status_code,404)
    def test_audio_manifest_and_baseline(self):
        manifest=json.loads((ROOT/'data/pronunciation_audio/manifest.json').read_text())['words'];self.assertGreaterEqual(len(manifest),1000)
        for word,record in manifest.items():
            path=audio_path(word);self.assertEqual(path.name,record['file']);self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),record['sha256'])
        self.assertEqual(len(list((ROOT/'data/audio').glob('*.wav'))),178)
