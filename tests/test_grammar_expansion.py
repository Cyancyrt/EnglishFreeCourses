import tempfile,unittest,hashlib,json,collections
from pathlib import Path
from fastapi.testclient import TestClient
from englishpro.app import create_app
from englishpro.course_data import LESSONS
from englishpro.grammar_data import GRAMMAR_LESSONS,CHAPTERS,LEGACY_CHAPTERS

class GrammarExpansionTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        self.c=TestClient(create_app(app_db=Path(t.name)/'app.sqlite',mode='preview'));self.addCleanup(self.c.close)
        r=self.c.post('/api/register',headers={'X-EnglishPro':'1'},json={'username':'grammarstudent','display_name':'Grammar Student','password':'grammar-password-123'})
        self.assertEqual(r.status_code,201,r.text);self.h={'X-EnglishPro':'1','X-CSRF-Token':r.json()['csrf']}
    def test_chapters_and_inventory(self):
        self.assertEqual(len(GRAMMAR_LESSONS),100)
        self.assertEqual(len(CHAPTERS),14)
        self.assertEqual(len(LEGACY_CHAPTERS),66)
        result=self.c.get('/api/course').json();rows=[x for x in result['items'] if x['skill']=='Grammar']
        self.assertEqual(len(rows),166);self.assertEqual(set(x['chapter'] for x in rows),set(CHAPTERS))
        self.assertEqual(set(x['chapter'] for x in GRAMMAR_LESSONS),set(CHAPTERS))
        self.assertEqual(set(x['level'] for x in GRAMMAR_LESSONS),{'Pre-A1','A1','A2','B1','B2','C1','C2'})
        self.assertEqual(len({x['title'] for x in LESSONS}),len(LESSONS))
        for r in GRAMMAR_LESSONS:
            self.assertEqual(len(r['steps']),3);self.assertEqual(len(r['examples']),2)
            self.assertTrue(r['practice']['model']);self.assertTrue(r['contrast']['before']);self.assertTrue(r['contrast']['after'])
            self.assertGreaterEqual(len(r['references']),2);self.assertTrue(all(x['url'].startswith('https://') for x in r['references']))
    def test_every_new_unit_loads_and_grades(self):
        for r in GRAMMAR_LESSONS:
            with self.subTest(lesson=r['id']):
                p='/api/course/'+r['id'];d=self.c.get(p);self.assertEqual(d.status_code,200);d=d.json()
                self.assertEqual(d['title'],r['title']);self.assertEqual(d['progress']['chapter'],r['chapter']);self.assertEqual(d['progress']['attempts'],0)
                self.assertTrue(d['prerequisite_title']);self.assertTrue(all('key' not in q for q in d['questions']))
                for offset in (1,0):
                    ans=[(q['key']+offset)%4 for q in r['questions']];res=self.c.post(p+'/submit',headers=self.h,json={'revision':d['revision'],'choices':ans});self.assertEqual(res.status_code,200,res.text);data=res.json();self.assertEqual(data['score'],0 if offset else 1);self.assertTrue(data['results'][0]['explanation']);self.assertEqual(data['progress']['complete'],not offset)
                self.assertEqual(self.c.get(p).json()['progress']['attempts'],2)
