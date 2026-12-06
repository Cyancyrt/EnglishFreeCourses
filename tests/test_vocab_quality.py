import csv,gzip,sqlite3,tempfile,unittest
from pathlib import Path
from contextlib import closing
from englishpro.core import ROOT
from englishpro.catalog import Catalog
from englishpro.dictionary import search
from englishpro.vocab_guide import GUIDES,notes
from build_dictionary import build,download
from unittest.mock import patch

class VocabularyQualityTests(unittest.TestCase):
    def test_coverage_and_required_fields(self):
        with (ROOT/'data/starter_words_v011.csv').open() as f: words={r['word'] for r in csv.DictReader(f)}
        self.assertTrue(words<=GUIDES.keys())
        for word,entries in GUIDES.items():
            for entry in entries:
                self.assertTrue(all(entry.values()),word)
                self.assertIn(entry['pos'],('n','v','a','r','prep'))
                self.assertTrue(entry['example'].endswith(('.', '?', '!')),word)
        self.assertEqual(notes('unlisted-nonsense-word'),[])
    def test_meanings_separate_and_no_fabrication(self):
        self.assertEqual(len(notes('bank')),2)
        self.assertIn('river',notes('bank')[1]['example'])
        self.assertEqual({r['pos'] for r in notes('record')},{'n','v'})
        self.assertEqual(len(notes('run')),3)
    def test_vocabulary_exact_search_and_approval(self):
        cat=Catalog(ROOT/'output/content.sqlite','preview')
        self.assertEqual(cat.vocabulary()['total'],1000)
        self.assertNotEqual(cat.vocabulary()['items'][0]['topic'],'frequency_candidate')
        d=cat.vocabulary('analysis')['items'][0];self.assertEqual(d['word'],'analysis');self.assertIn('analisis',d['learner_notes'][0]['meaning']);self.assertTrue(d['entries'])
        self.assertFalse(Catalog(ROOT/'output/content.sqlite','approved').vocabulary()['items'])
        d=search(ROOT/'output/content.sqlite','preview','analysis')['items'][0];self.assertEqual(d['learner_notes'],notes('analysis'))
    def test_all_senses_exact_lookup_source_order(self):
        with tempfile.TemporaryDirectory() as t:
            db=Path(t)/'test.sqlite';xml=Path(t)/'test.xml.gz'
            with closing(sqlite3.connect(db)) as c,c:
                c.executescript("CREATE TABLE content(id TEXT,kind TEXT,payload_json TEXT);CREATE TABLE learning_catalog(content_id TEXT,lookup_key TEXT);")
            ids=list(range(10,0,-1));links=''.join(f'<Sense id="s{i}" synset="f{i:02}"/>' for i in ids);synsets=''.join(f'<Synset id="f{i:02}" partOfSpeech="n"><Definition>Meaning {i}</Definition></Synset>' for i in ids)
            xml.write_bytes(gzip.compress(f'<LexicalResource><Lexicon><LexicalEntry><Lemma writtenForm="testword"/>{links}</LexicalEntry>{synsets}</Lexicon></LexicalResource>'.encode()))
            build(db,xml,1,1)
            exact=search(db,'preview','testword')['items'][0];self.assertEqual(len(exact['senses']),10);self.assertEqual(exact['senses'][0]['definition'],'Meaning 10');self.assertEqual(exact['learner_notes'],[])
            prefix=search(db,'preview','test')['items'][0];self.assertEqual(len(prefix['senses']),4);self.assertEqual(prefix['sense_count'],10)
    def test_invalid_download_not_accepted(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'wn.gz';p.write_bytes(b'invalid')
            def write_invalid(args,check):Path(args[args.index('--output')+1]).write_bytes(b'invalid')
            with patch('subprocess.run',side_effect=write_invalid) as run:
                with self.assertRaises(RuntimeError):download(p)
                self.assertEqual(run.call_count,2)
            self.assertFalse(p.with_suffix('.part').exists())
