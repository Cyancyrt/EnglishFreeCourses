"""Expanded course content, placement balance, authorization and persisted practice."""
import tempfile,unittest,json,collections,hashlib
from pathlib import Path
from fastapi.testclient import TestClient
from englishpro.app import create_app
from englishpro.core import connect
from englishpro.course import BY_ID, BY_TITLE, LEVELS, PLACEMENT_TITLES
from englishpro.course_data import LESSONS
from englishpro.placement import bank

class CourseTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.db=Path(self.tmp.name)/'app.sqlite';self.app=create_app(app_db=self.db,mode='preview');self.client=TestClient(self.app);self.addCleanup(self.client.close)
        self.headers=self.register(self.client,'courseuser')
    def register(self,client,name):
        r=client.post('/api/register',headers={'X-EnglishPro':'1'},json={'username':name,'display_name':name,'password':'course-password-123'});self.assertEqual(r.status_code,201,r.text);return {'X-EnglishPro':'1','X-CSRF-Token':r.json()['csrf']}
    def test_content_inventory(self):
        self.assertEqual(len(LESSONS),160);self.assertEqual(len(BY_ID),160);self.assertEqual(len(BY_TITLE),160);self.assertEqual(set(r['level'] for r in LESSONS),set(LEVELS));self.assertEqual(sum(len(r['questions']) for r in LESSONS),207);self.assertEqual(sum(len(r.get('lexical',[])) for r in LESSONS),150)
        seen=set()
        for r in LESSONS:
            self.assertEqual(r['revision'],hashlib.sha256(json.dumps({k:v for k,v in r.items() if k!='revision'},sort_keys=True,ensure_ascii=False).encode()).hexdigest())
            self.assertTrue(r['explanation']);self.assertIn(r['prerequisite'],[None,*BY_ID]);self.assertTrue(r['examples'] or r.get('passage') or r.get('lexical'))
            parents=set();parent=r['prerequisite']
            while parent:
                self.assertNotIn(parent,parents);parents.add(parent);parent=BY_ID[parent]['prerequisite']
            for q in r['questions']:
                self.assertNotIn(q['stem'],seen);seen.add(q['stem']);self.assertEqual(len(set(q['options'])),4);self.assertIn(q['key'],range(4));self.assertTrue(q['explanation'])
        self.assertTrue(all(t in BY_TITLE for t in PLACEMENT_TITLES));self.assertEqual(collections.Counter(q['key'] for q in bank()),{0:6,1:6,2:6,3:6})
    def test_answer_privacy_and_progress(self):
        r=LESSONS[0];id=r['id'];path='/api/course/'+id
        d=self.client.get(path).json();self.assertEqual(d['progress']['attempts'],0);self.assertTrue(all('key' not in q and 'explanation' not in q for q in d['questions']))
        keys=[q['key'] for q in r['questions']];wrong=[(k+1)%4 for k in keys]
        payload={'choices':wrong,'revision':r['revision']};self.assertEqual(self.client.post(path+'/submit',json=payload).status_code,403)
        x=self.client.post(path+'/submit',headers=self.headers,json=payload);self.assertEqual(x.status_code,200,x.text);self.assertEqual(x.json()['score'],0);self.assertFalse(x.json()['progress']['complete']);self.assertTrue(all('explanation' in q for q in x.json()['results']))
        payload['choices']=keys;x=self.client.post(path+'/submit',headers=self.headers,json=payload);self.assertEqual(x.status_code,200,x.text);self.assertEqual(x.json()['score'],len(keys));self.assertTrue(x.json()['progress']['complete']);self.assertTrue(all(q['correct'] and q['explanation'] for q in x.json()['results']))
        self.assertEqual(self.client.get(path).json()['progress']['attempts'],2)
        again=TestClient(create_app(app_db=self.db,mode='preview'));self.addCleanup(again.close);again.post('/api/login',headers={'X-EnglishPro':'1'},json={'username':'courseuser','password':'course-password-123'});self.assertTrue(again.get(path).json()['progress']['complete'])
    def test_validation_and_isolation(self):
        r=LESSONS[0];path='/api/course/'+r['id']+'/submit';keys=[q['key'] for q in r['questions']]
        for p in ({'choices':[True]*len(keys),'revision':r['revision']},{'choices':[4]*len(keys),'revision':r['revision']},{'choices':[],'revision':r['revision']},{'choices':keys,'revision':r['revision'],'extra':1}):self.assertEqual(self.client.post(path,json=p,headers=self.headers).status_code,422)
        self.assertEqual(self.client.post(path,json={'choices':keys,'revision':'wrong'},headers=self.headers).status_code,409)
        self.assertEqual(self.client.post(path,json={'choices':keys,'revision':r['revision']},headers=self.headers).status_code,200)
        other=TestClient(self.app);self.addCleanup(other.close);self.register(other,'othercourse');self.assertEqual(other.get('/api/course/'+r['id']).json()['progress']['attempts'],0)
        self.assertEqual(TestClient(self.app).get('/api/course').status_code,401)
    def test_recommendations_and_prerequisite(self):
        self.assertTrue(self.client.get('/api/course').json()['recommended'])
        self.assertEqual(self.client.post('/api/placement/start',headers=self.headers,json={}).status_code,200)
        for q in bank():self.assertEqual(self.client.post('/api/placement/answer',headers=self.headers,json={'item_id':q['id'],'choice':(q['key']+1)%4 if q['id']=='pl-05' else q['key']}).status_code,200)
        self.assertEqual(self.client.post('/api/placement/finish',headers=self.headers,json={}).status_code,200)
        d=self.client.get('/api/course').json()['recommended'];ids=[x['id'] for x in d];t=BY_TITLE['Mixed and inverted conditionals'];self.assertIn(t['id'],ids);self.assertLess(ids.index(t['prerequisite']),ids.index(t['id']))
    def test_approved_gate(self):
        c=TestClient(create_app(app_db=self.db,mode='approved'));self.addCleanup(c.close);c.post('/api/login',headers={'X-EnglishPro':'1'},json={'username':'courseuser','password':'course-password-123'});self.assertEqual(c.get('/api/course').status_code,403)
    def test_legacy_user_data_preserved(self):
        with connect(self.db) as db:
            self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],8);before=db.execute('SELECT * FROM users').fetchall();self.assertEqual(len(before),1)
        create_app(app_db=self.db,mode='preview')
        with connect(self.db) as db:self.assertEqual([tuple(x) for x in db.execute('SELECT * FROM users')],[tuple(x) for x in before]);self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])
