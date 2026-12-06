import json,tempfile,unittest,shutil,sqlite3,wave
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from englishpro.core import ROOT,connect,migrate,create_user
from englishpro.app import create_app
from englishpro.catalog import Catalog
from englishpro.learning import validate,check_response,install_seed
from englishpro.mock import MODULES,BANK,blueprint
from englishpro.intelligence import formative,next_interval
from englishpro.toefl_seed import install as install_toefl
from englishpro.ielts_seed import install as install_ielts
from englishpro.toeic_seed import install as install_toeic
from englishpro.mock_seed import install
import collect,port_data,governance
H={'X-EnglishPro':'1'};PW='phase-seven-password'
class Phase7Content(unittest.TestCase):
    def test_blueprints(self):
        expected={('toefl','itp-l1'):140,('toefl','itp-l2'):95,('toefl','itp-speaking'):4,('toefl','ibt-2026'):120,('ielts','academic'):85,('ielts','general'):85,('toeic','lr'):200,('toeic','speaking'):11,('toeic','writing'):8}
        for (exam,p),n in expected.items():
            secs=blueprint(exam,p);self.assertEqual(sum(s['items'] for s in secs),n)
            ids=[x for s in secs for g,q in s['quota'].items() for x in BANK[exam][g][:q]];self.assertEqual(len(ids),n);self.assertEqual(len(set(ids)),n)
    def test_seed_validation_and_audio(self):
        rows=json.loads((ROOT/'data/phase7_items.json').read_text());self.assertEqual(len(rows),699);self.assertEqual(len({i['id'] for i in rows}),699);cat=Catalog(ROOT/'output/content.sqlite','preview')
        with connect(cat.path,True) as db:
            for i in rows:
                p=i['payload'];row=cat.get(i['id']);self.assertIsNotNone(row)
                if i['kind']=='exercise':
                    validate('exercise',i['skill'],i['exam_scope'],p,db);self.assertNotIn('key',row['payload']);self.assertNotIn('explanation',row['payload'])
                    if 'key' in p:self.assertTrue(check_response(p,p['key'][0] if p['exercise_type'] in ('cloze','short_answer') else p['key'],True)['correct'],i['id'])
                if i['kind']=='transcript':
                    self.assertNotIn('text',row['payload']);path=cat.media(i['id']);self.assertTrue(path)
                    with wave.open(str(path)) as w:self.assertGreater(w.getnframes(),0)
    def test_seed_archive_preservation(self):
        with tempfile.TemporaryDirectory() as t,connect(Path(t)/'content.sqlite') as db:
            collect.setup(db);port_data.rebuild(db);install(db);install(db);id=BANK['toeic']['p5'][0];db.execute('DELETE FROM draft_items WHERE id=?',(id,));db.commit();port_data.rebuild(db);install(db);self.assertEqual(db.execute("SELECT count(*) FROM draft_items WHERE id LIKE 'p7-%'").fetchone()[0],698)
    def test_migration(self):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'app.sqlite';migrate(path)
            with connect(path) as db:
                uid=create_user(db,'learner','Learner',PW);db.execute('INSERT INTO toeic_attempts(id,user_id,mode,profile,version,section,slots,answers,started_at,deadline,state) VALUES(?,?,?,?,?,?,?,?,?,?,?)',('prior',uid,'preview','lr','v','reading','[]','{}',1,2,'active'));db.execute('DROP TABLE mock_attempts');db.execute('DROP TABLE repetition_cards');db.execute('PRAGMA user_version=5')
            migrate(path);migrate(path)
            with connect(path) as db:self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],7);self.assertEqual(db.execute('SELECT id FROM toeic_attempts').fetchone()[0],'prior');self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])
    def test_interval_rules(self):
        self.assertEqual(next_interval(8,'again'),(0,600));self.assertEqual(next_interval(0,'good'),(1,86400));self.assertEqual(next_interval(3,'good'),(6,518400));self.assertEqual(next_interval(180,'easy'),(180,15552000))
    def test_diagnostics(self):
        d=formative('essay','A clear sentence.\nA second sentence.');self.assertEqual(d['word_count'],6);self.assertEqual(d['sentences_approx'],2);self.assertEqual(d['paragraphs_approx'],2);self.assertEqual(formative('speaking','My notes')['kind'],'notes_only');self.assertNotIn('score',d)
class Phase7Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.fixture=Path(cls.tmp.name)/'fixture.sqlite'
        with connect(cls.fixture) as db:collect.setup(db);port_data.rebuild(db);install_seed(db);install_toefl(db);install_ielts(db);install_toeic(db);install(db)
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.cdb=Path(self.t.name)/'content.sqlite';shutil.copy2(self.fixture,self.cdb);self.adb=Path(self.t.name)/'app.sqlite';self.app=create_app(self.cdb,self.adb,'preview');self.c=TestClient(self.app);self.other=TestClient(self.app)
        for j,c in enumerate((self.c,self.other)):
            self.assertEqual(c.post('/api/register',headers=H,json={'username':f'learner{j}','display_name':'Learner','password':PW}).status_code,201)
    def tearDown(self):self.c.close();self.other.close();self.t.cleanup()
    def req(self,method,path,data=None,c=None):
        c=self.c if c is None else c;return c.request(method,'/api'+path,headers={**H,'X-CSRF-Token':c.get('/api/me').json()['csrf']},json=data)
    def start(self,e='toeic',p='lr'):
        r=self.req('POST','/mock/attempts',{'exam':e,'profile':p});self.assertEqual(r.status_code,201,r.text);return r.json()
    def key(self,i):
        with connect(self.cdb,True) as db:p=json.loads(db.execute('SELECT payload_json FROM draft_items WHERE id=?',(i['id'],)).fetchone()[0])
        return p['key'][0] if p['exercise_type'] in ('cloze','short_answer') else p.get('key','A response with relevant details.')
    def save(self,d,i=0,v=None,c=None):
        it=d['items'][i];return self.req('PUT','/mock/attempts/'+d['id']+'/response',{'item_id':it['id'],'response':self.key(it) if v is None else v},c)
    def finish(self,d):return self.req('POST','/mock/attempts/'+d['id']+'/finish-section')
    def next(self,d):return self.req('POST','/mock/attempts/'+d['id']+'/next')
    def test_all_nine_profiles_full_sequences(self):
        profiles=self.c.get('/api/mock/profiles').json()['profiles'];self.assertEqual(len(profiles),9);self.assertTrue(all(x['available'] for x in profiles))
        for p in profiles:
            d=self.start(p['exam'],p['profile']);ids=set()
            for j,s in enumerate(p['sections']):
                self.assertEqual(len(d['items']),s['items']);self.assertEqual(d['deadline']-d['server_now'],s['seconds']);self.assertFalse(ids.intersection(i['id'] for i in d['items']));ids.update(i['id'] for i in d['items']);self.assertIsNone(d['feedback']);self.assertTrue(all('key' not in i['payload'] for i in d['items']));self.assertEqual(self.save(d).status_code,200)
                r=self.finish(d);self.assertEqual(r.status_code,200,r.text);d=r.json()
                if j<len(p['sections'])-1:self.assertEqual(d['state'],'between');self.assertIsNone(d['feedback']);self.assertEqual(d['items'],[]);d=self.next(d).json()
            self.assertEqual(d['state'],'finished');self.assertFalse(d['official_score']);self.assertEqual(len(ids),sum(s['items'] for s in p['sections']));self.assertEqual(len(d['summary']['sections']),len(p['sections']))
            for j in range(len(p['sections'])):
                r=self.c.get('/api/mock/attempts/'+d['id']+'?review='+str(j));self.assertEqual(r.status_code,200);self.assertTrue(r.json()['feedback'])
    def test_access_csrf_and_isolation(self):
        with TestClient(self.app) as c:self.assertEqual(c.get('/api/mock/profiles').status_code,401);self.assertEqual(c.get('/api/intelligence/dashboard').status_code,401)
        self.assertEqual(self.c.post('/api/mock/attempts',headers=H,json={'exam':'toeic','profile':'lr'}).status_code,403);d=self.start();path='/mock/attempts/'+d['id'];self.assertEqual(self.other.get('/api'+path).status_code,404);self.assertEqual(self.save(d,c=self.other).status_code,404);self.assertEqual(self.req('POST',path+'/finish-section',c=self.other).status_code,404);self.assertEqual(self.other.get('/api/mock/attempts').json()['items'],[])
    def test_invalid_and_one_open(self):
        self.assertEqual(self.req('POST','/mock/attempts',{'exam':'bad','profile':'lr'}).status_code,400);d=self.start();self.assertEqual(self.req('POST','/mock/attempts',{'exam':'toefl','profile':'itp-l1'}).status_code,409);self.assertEqual(self.next(d).status_code,409);self.assertEqual(self.req('PUT','/mock/attempts/'+d['id']+'/response',{'item_id':BANK['toeic']['p5'][0],'response':0}).status_code,400);self.assertEqual(self.save(d,v=99).status_code,400)
    def test_resume_clear_and_final_feedback(self):
        d=self.start('toeic','lr');path='/api/mock/attempts/'+d['id'];self.assertEqual(self.save(d).status_code,200);r=self.c.get(path).json();self.assertEqual(r['deadline'],d['deadline']);self.assertEqual(r['answers'][d['items'][0]['id']],self.key(d['items'][0]));self.assertEqual(self.req('PUT',path[4:]+'/response',{'item_id':d['items'][0]['id'],'response':None}).status_code,200);self.assertEqual(self.c.get(path).json()['answers'],{});self.assertEqual(self.save(d).status_code,200);r=self.finish(d).json();self.assertEqual(r['state'],'between');self.assertEqual(self.c.get(path+'?review=0').status_code,409);self.assertEqual(self.finish(d).json()['state'],'between');self.assertEqual(self.save(d).status_code,409);d=self.next(d).json();self.assertEqual(self.save(d).status_code,200);r=self.finish(d).json();self.assertEqual(r['summary']['objective_total'],200);self.assertEqual(r['summary']['correct'],2);self.assertEqual(self.finish(d).json()['summary'],r['summary']);self.assertEqual(self.c.get(path+'?review=0').json()['feedback'][next(iter(self.c.get(path+'?review=0').json()['answers']))]['correct'],True)
    def test_expiry(self):
        d=self.start('toefl','itp-speaking');self.assertEqual(self.save(d).status_code,200)
        # DB deadline manipulation is a server-side fixture, not a client capability.
        with connect(self.adb) as db:db.execute('UPDATE mock_attempts SET deadline=1 WHERE id=?',(d['id'],))
        self.assertEqual(self.save(d).status_code,409);r=self.c.get('/api/mock/attempts/'+d['id']).json();self.assertEqual(r['state'],'finished');self.assertEqual(r['summary']['sections'][0]['reason'],'expired');self.assertIsNone(r['summary']['accuracy'])
    def test_withdrawal_and_quota_gate(self):
        d=self.start('toeic','lr');id=d['items'][0]['id'];withheld=d['items'][0]['stimulus']['id']
        with connect(self.cdb) as db:db.execute('DELETE FROM draft_items WHERE id=?',(withheld,))
        self.assertEqual(self.c.get('/api/mock/attempts/'+d['id']).status_code,409);self.assertEqual(self.save(d).status_code,409);self.assertEqual(self.req('POST','/mock/attempts/'+d['id']+'/abandon').status_code,200);self.assertEqual(self.req('POST','/mock/attempts',{'exam':'toeic','profile':'lr'}).status_code,409)
    def test_approved_gating(self):
        with TestClient(create_app(self.cdb,self.adb,'approved')) as c:
            self.assertEqual(c.post('/api/login',headers=H,json={'username':'learner0','password':PW}).status_code,200);p=c.get('/api/mock/profiles').json()['profiles'];self.assertFalse(any(x['available'] for x in p));self.assertEqual(self.req('POST','/mock/attempts',{'exam':'toeic','profile':'lr'},c).status_code,409);self.assertEqual(c.get('/api/intelligence/dashboard').json()['recommendations'],[])
    def test_analytics_empty_and_latest_distinct(self):
        d=self.c.get('/api/intelligence/dashboard').json();self.assertTrue(all(s['mastery_estimate'] is None for s in d['skills']));i=self.c.get('/api/catalog/question-001').json()
        for v in (0,1):self.assertEqual(self.req('POST','/practice/question-001/answer',{'choice':v,'revision':i['revision']}).status_code,200)
        d=self.c.get('/api/intelligence/dashboard').json();s=next(s for s in d['skills'] if s['skill']==i['skill']);self.assertEqual(s['unique_items'],1);self.assertEqual(s['attempts'],2);self.assertEqual(s['correct'],1);self.assertEqual(s['mastery_estimate'],66.7);self.assertTrue(all(s['unique_items']==0 for s in self.other.get('/api/intelligence/dashboard').json()['skills']))
    def test_analytics_mock_and_subjective(self):
        d=self.start('toeic','writing');self.assertEqual(self.save(d).status_code,200);self.assertEqual(self.finish(d).status_code,200);s=next(s for s in self.c.get('/api/intelligence/dashboard').json()['skills'] if s['skill']=='writing');self.assertEqual(s['subjective_submissions'],1);self.assertIsNone(s['mastery_estimate'])
        d=self.start('toefl','itp-l2');self.assertEqual(self.save(d).status_code,200);d=self.next(self.finish(d).json()).json();self.assertEqual(self.save(d).status_code,200);d=self.next(self.finish(d).json()).json();self.assertEqual(self.save(d).status_code,200);self.assertEqual(self.finish(d).status_code,200);skills=self.c.get('/api/intelligence/dashboard').json()['skills'];self.assertEqual(sum(s['unique_items'] for s in skills),3)
    def test_repetition_due_and_revision(self):
        i=self.c.get('/api/catalog/lesson-001').json();p={'item_id':i['id'],'revision':i['revision'],'rating':'again'};r=self.req('POST','/intelligence/review',p);self.assertEqual(r.status_code,200);self.assertEqual(r.json()['interval_days'],0);self.assertEqual(self.req('POST','/intelligence/review',p).status_code,409)
        with connect(self.adb) as db:db.execute('UPDATE repetition_cards SET due_at=1')
        self.assertEqual(self.c.get('/api/intelligence/dashboard').json()['due_count'],1);self.assertEqual(self.other.get('/api/intelligence/dashboard').json()['due_count'],0);p['rating']='good';self.assertEqual(self.req('POST','/intelligence/review',p).json()['interval_days'],1)
        with connect(self.cdb) as db:db.execute("UPDATE draft_items SET origin='changed' WHERE id='lesson-001'")
        self.assertEqual(self.c.get('/api/intelligence/dashboard').json()['repetition'],[]);self.assertEqual(self.req('POST','/intelligence/review',p).status_code,409);self.assertEqual(self.req('DELETE','/intelligence/review/lesson-001').status_code,200)
    def test_diagnostics_in_api(self):
        d=self.start('toeic','writing');self.assertEqual(self.save(d,v='A clear sentence. Another sentence.').status_code,200);self.assertEqual(self.finish(d).status_code,200);r=self.c.get('/api/mock/attempts/'+d['id']+'?review=0').json();f=r['feedback'][d['items'][0]['id']];self.assertIsNone(f['correct']);self.assertEqual(f['diagnostics']['sentences_approx'],2)
if __name__=='__main__':unittest.main()
