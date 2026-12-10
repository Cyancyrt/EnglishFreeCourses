import collections,hashlib,json,tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
from englishpro.app import create_app
from englishpro.course_data import LESSONS
from englishpro.scholarship_data import LESSONS as NEW
from englishpro.lesson_plus import GUIDES
from englishpro.glossary import for_lesson, TERMS
from englishpro.core import connect

class ScholarshipGlossaryTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.db=Path(t.name)/'app.sqlite';self.app=create_app(app_db=self.db,mode='preview');self.c=TestClient(self.app);self.addCleanup(self.c.close)
        r=self.c.post('/api/register',headers={'X-EnglishPro':'1'},json={'username':'scholar','display_name':'Scholar','password':'scholar-test-1234'});self.assertEqual(r.status_code,201,r.text);self.h={'X-EnglishPro':'1','X-CSRF-Token':r.json()['csrf']}
    def test_glossary_every_lesson(self):
        self.assertEqual(len(TERMS),293);self.assertEqual(len(LESSONS),296)
        for row in LESSONS:
            with self.subTest(id=row['id']):
                r=self.c.get('/api/course/'+row['id']);self.assertEqual(r.status_code,200);d=r.json();self.assertTrue(d['glossary']);self.assertEqual(d['glossary'],for_lesson(row));self.assertTrue(all(x['term'] and x['definition'] for x in d['glossary']));self.assertEqual(len({x['term'].casefold() for x in d['glossary']}),len(d['glossary']));self.assertTrue(all('key' not in q and 'explanation' not in q for q in d['questions']))
        for id in GUIDES:
            r=self.c.get('/api/catalog/'+id);self.assertEqual(r.status_code,200,r.text);self.assertTrue(r.json()['glossary'])
        g=self.c.get('/api/course/grammar-085').json()['glossary'];self.assertIn('Predikat finit',[x['term'] for x in g]);self.assertNotIn('Kata palsu',[x['term'] for x in g])
    def test_all_new_units_submit_and_progress(self):
        self.assertEqual(len(NEW),36);self.assertEqual(sum(len(r['questions']) for r in NEW),58)
        for r in NEW:
            with self.subTest(id=r['id']):
                path='/api/course/'+r['id'];data=self.c.get(path).json();self.assertTrue(data['glossary']);self.assertEqual(data['revision'],r['revision'])
                wrong=[(q['key']+1)%4 for q in r['questions']];correct=[q['key'] for q in r['questions']]
                for ans,expected in ((wrong,0),(correct,len(correct))):
                    res=self.c.post(path+'/submit',headers=self.h,json={'choices':ans,'revision':r['revision']});self.assertEqual(res.status_code,200,res.text);self.assertEqual(res.json()['score'],expected);self.assertTrue(all(x['explanation'] for x in res.json()['results']))
                self.assertTrue(self.c.get(path).json()['progress']['complete'])
        self.assertEqual(sum(x['complete'] for x in self.c.get('/api/course').json()['scholarship']['evidence']),27)
    def test_target_track_evidence_and_isolation(self):
        d=self.c.get('/api/course').json()['scholarship'];self.assertEqual(d['target'],'TOEFL');self.assertIsNone(d['official_score_estimate']);self.assertFalse(d['calibrated']);self.assertEqual(d['writing_speaking_evaluation'],'self_review_only');self.assertNotIn('IELTS',[x['skill'] for x in d['evidence']]);self.assertTrue(d['recommended']);self.assertEqual(sum(x['complete'] for x in d['evidence']),0)
        p=self.c.patch('/api/me',headers=self.h,json={'display_name':'Scholar','track':'IELTS'})
        if p.status_code==405:p=self.c.post('/api/me',headers=self.h,json={'display_name':'Scholar','track':'IELTS'})
        self.assertEqual(p.status_code,200,p.text);d=self.c.get('/api/course').json()['scholarship'];self.assertEqual(d['target'],'IELTS');self.assertNotIn('TOEFL',[x['skill'] for x in d['evidence']]);self.assertIn('IELTS',[x['skill'] for x in d['evidence']])
        # Each recommendation prerequisite precedes its dependent or is already complete.
        ids=[r['id'] for r in d['recommended']]
        for r in d['recommended']:
            if r['prerequisite']:self.assertIn(r['prerequisite'],ids[:ids.index(r['id'])])
        self.assertEqual(TestClient(self.app).get('/api/course').status_code,401)
    def test_glossary_does_not_inspect_quiz_keys(self):
        row={'title':'Plain','skill':'Vocabulary','questions':[{'stem':'inversion','explanation':'finite verb','key':0}]}
        self.assertEqual(for_lesson(row),[{'term':'Konteks','definition':'Situasi atau kalimat yang membantu menentukan arti kata.'}])
