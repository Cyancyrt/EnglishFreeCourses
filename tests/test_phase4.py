import json,tempfile,unittest,time,sqlite3,shutil
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from englishpro.app import create_app
from englishpro.core import ROOT,connect,migrate,create_user
from englishpro.toefl import BANK,TASKS,PROFILES
from englishpro.toefl_seed import install
from englishpro.learning import validate,check_response
from englishpro.catalog import Catalog
import collect,port_data,governance,export_app
PASSWORD='phase-four-test-password';H={'X-EnglishPro':'1'}
class TOEFLContent(unittest.TestCase):
    def test_reference_profiles(self):
        self.assertEqual(set(PROFILES),{'itp-l1','itp-l2','itp-speaking','ibt-2026'})
        self.assertEqual([(sum(s['official_items'] for s in PROFILES[k]['sections'].values()),sum(s['official_minutes'] for s in PROFILES[k]['sections'].values())) for k in PROFILES],[(140,115),(95,70),(4,15),(120,90)])
        self.assertEqual(len({g for s in PROFILES['ibt-2026']['sections'].values() for g in s['task_groups']}),12)
    def test_seed_contract_and_keys(self):
        with connect(ROOT/'output/content.sqlite',True) as db:
            cat=Catalog(ROOT/'output/content.sqlite','preview');self.assertEqual(db.execute("select count(*) from draft_items where id like 'p4-%'").fetchone()[0],84)
            self.assertEqual(len(BANK),21);self.assertEqual(sum(map(len,BANK.values())),59)
            for group,ids in BANK.items():
                for ident in ids:
                    i=cat.get(ident);self.assertEqual(i['skill'],TASKS[group][1]);self.assertEqual(i['payload']['exercise_type'],TASKS[group][2]);self.assertNotIn('key',i['payload']);self.assertEqual(i['payload']['unit'],group)
                    p=json.loads(db.execute('select payload_json from draft_items where id=?',(ident,)).fetchone()[0]);validate('exercise',i['skill'],'TOEFL',p,db)
                    if 'key' in p:self.assertTrue(check_response(p,p['key'][0] if p['exercise_type']=='cloze' else p['key'],True)['correct'])
                    if i.get('stimulus',{}).get('kind')=='transcript':self.assertTrue(cat.media(i['stimulus']['id']));self.assertNotIn('text',i['stimulus']['payload'])
            self.assertEqual(db.execute('select count(*) from reviewed_drafts').fetchone()[0],0)
    def test_no_private_export_leak(self):
        d=json.loads((ROOT/'output/preview/learner.json').read_text());self.assertEqual(len([i for i in d['items'] if not i['id'].startswith(('p5-','p6-','p7-'))]),573)
        for i in d['items']:
            if i['id'].startswith('p4-'):self.assertFalse({'key','explanation'}&set(i['payload']))
    def test_rebuild_and_idempotent_install(self):
        with tempfile.TemporaryDirectory() as t,connect(Path(t)/'content.sqlite') as db:
            collect.setup(db);port_data.rebuild(db);install(db);install(db);db.commit();port_data.rebuild(db);install(db)
            self.assertEqual(db.execute("select count(*) from draft_items where id like 'p4-%'").fetchone()[0],84)
            self.assertEqual(db.execute("select count(*) from author_revisions where item_id like 'p4-%'").fetchone()[0],84)
    def test_v2_migration_preserves_users_and_learning(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'app.sqlite';migrate(p)
            with connect(p) as db:
                uid=create_user(db,'learner','Learner',PASSWORD);db.execute('insert into learning_sessions(id,user_id,mode,item_id,revision,updated_at) values(?,?,?,?,?,?)',('test',uid,'preview','p3-002','rev',1));db.execute('drop table toefl_attempts');db.execute('pragma user_version=2')
            migrate(p);migrate(p)
            with connect(p) as db:self.assertEqual(db.execute('pragma user_version').fetchone()[0],8);self.assertEqual(db.execute('select count(*) from learning_sessions').fetchone()[0],1);self.assertEqual(db.execute('select count(*) from users').fetchone()[0],1);self.assertEqual(db.execute('pragma foreign_key_check').fetchall(),[])
class TOEFLIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.cdb=Path(self.tmp.name)/'content.sqlite';self.adb=Path(self.tmp.name)/'app.sqlite'
        with connect(self.cdb) as db:collect.setup(db);port_data.rebuild(db);install(db)
        self.app=create_app(self.cdb,self.adb,'preview');self.clients=[TestClient(self.app),TestClient(self.app)]
        for i,c in enumerate(self.clients):self.assertEqual(c.post('/api/register',headers=H,json={'username':f'student{i}','display_name':'Student','password':PASSWORD}).status_code,201)
        self.c=self.clients[0]
    def tearDown(self):
        for c in self.clients:c.close()
        self.tmp.cleanup()
    def req(self,method,path,data=None,c=None):
        c=self.c if c is None else c;return c.request(method,'/api/toefl'+path,json=data,headers={**H,'X-CSRF-Token':c.get('/api/me').json()['csrf']})
    def start(self,profile='itp-l1',section='structure',task=None,c=None):
        r=self.req('POST','/attempts',dict(profile=profile,section=section,task=task),c);self.assertEqual(r.status_code,201,r.text);return r.json()
    def answer(self,d,i=0,value=None,c=None):
        item=d['items'][i]
        if value is None:
            with connect(self.cdb,True) as db:p=json.loads(db.execute('select payload_json from draft_items where id=?',(item['id'],)).fetchone()[0])
            value=p.get('key','My spoken response notes.')
            if p['exercise_type']=='cloze':value=value[0]
        return self.req('PUT','/attempts/'+d['id']+'/response',{'item_id':item['id'],'response':value},c)
    def test_auth_and_csrf(self):
        with TestClient(self.app) as anonymous:self.assertEqual(anonymous.get('/api/toefl/profiles').status_code,401)
        self.assertEqual(self.c.post('/api/toefl/attempts',headers=H,json={'profile':'itp-l1','section':'structure'}).status_code,403)
    def test_all_sections_and_task_groups(self):
        for profile,p in PROFILES.items():
            for sec,s in p['sections'].items():
                d=self.start(profile,sec);self.assertEqual({x['task'] for x in d['items']},set(s['task_groups']));self.assertIsNone(d['feedback']);self.assertEqual(self.answer(d).status_code,200);r=self.req('POST','/attempts/'+d['id']+'/finish');self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['summary']['answered'],1);self.assertFalse(r.json()['official_score'])
    def test_all_21_individual_tasks(self):
        used=set()
        for profile,p in PROFILES.items():
            for sec,s in p['sections'].items():
                for group in s['task_groups']:
                    if group in used:continue
                    used.add(group);d=self.start(profile,sec,group);self.assertEqual({x['task'] for x in d['items']},{group});self.assertEqual(self.answer(d).status_code,200);self.assertEqual(self.req('POST','/attempts/'+d['id']+'/finish').status_code,200)
        self.assertEqual(used,set(TASKS))
    def test_invalid_profile_section_task(self):
        for profile,sec,task in [('bad','structure',None),('itp-l1','writing',None),('ibt-2026','reading','itp_error')]:self.assertEqual(self.req('POST','/attempts',dict(profile=profile,section=sec,task=task)).status_code,400)
    def test_save_resume_score_and_idempotency(self):
        d=self.start();id=d['id'];self.assertEqual(self.answer(d).status_code,200);self.assertEqual(self.answer(d,1,0).status_code,200);r=self.c.get('/api/toefl/attempts/'+id).json();self.assertEqual(len(r['answers']),2);self.assertIsNone(r['feedback']);self.assertEqual(r['deadline'],d['deadline']);self.assertEqual(self.req('POST','/attempts',{'profile':'itp-l2','section':'reading'}).status_code,409)
        r=self.req('POST','/attempts/'+id+'/finish').json();self.assertEqual(r['summary']['objective_total'],10);self.assertEqual(r['summary']['answered'],2);self.assertGreaterEqual(r['summary']['correct'],1);self.assertEqual(self.req('POST','/attempts/'+id+'/finish').json()['summary'],r['summary']);self.assertEqual(self.answer(d).status_code,409)
    def test_expiration_server_enforced(self):
        d=self.start();self.assertEqual(self.answer(d).status_code,200)
        with patch('englishpro.toefl.time.time',return_value=d['deadline']+1):
            self.assertEqual(self.answer(d,1).status_code,409);r=self.c.get('/api/toefl/attempts/'+d['id']).json();self.assertEqual(r['state'],'finished');self.assertEqual(r['summary']['reason'],'expired');self.assertEqual(r['summary']['answered'],1)
    def test_invalid_and_clear_response(self):
        d=self.start();id=d['id'];self.assertEqual(self.answer(d,value=999).status_code,400);self.assertEqual(self.answer(d,value=True).status_code,400);self.assertEqual(self.req('PUT','/attempts/'+id+'/response',{'item_id':'bad','response':0}).status_code,400);self.assertEqual(self.answer(d).status_code,200);self.assertEqual(self.req('PUT','/attempts/'+id+'/response',{'item_id':d['items'][0]['id'],'response':None}).status_code,200);self.assertEqual(self.c.get('/api/toefl/attempts/'+id).json()['answers'],{})
    def test_owner_isolation(self):
        d=self.start();id=d['id'];other=self.clients[1];self.assertEqual(other.get('/api/toefl/attempts/'+id).status_code,404);self.assertEqual(self.answer(d,c=other).status_code,404);self.assertEqual(self.req('POST','/attempts/'+id+'/finish',c=other).status_code,404);self.assertEqual(other.get('/api/toefl/attempts').json()['items'],[])
    def test_revision_invalidation_and_abandon(self):
        d=self.start();id=d['id'];with_id=d['items'][0]['id']
        with connect(self.cdb) as db:db.execute("update draft_items set origin='revised' where id=?",(with_id,))
        self.assertEqual(self.c.get('/api/toefl/attempts/'+id).status_code,409);self.assertEqual(self.answer(d).status_code,409);self.assertEqual(self.req('POST','/attempts/'+id+'/abandon').status_code,200);self.start()
    def test_approved_gate_mode_isolation(self):
        d=self.start();approved=TestClient(create_app(self.cdb,self.adb,'approved'));self.clients.append(approved);approved.post('/api/login',headers=H,json={'username':'student0','password':PASSWORD});self.assertEqual(approved.get('/api/toefl/attempts/'+d['id']).status_code,404);self.assertTrue(all(v['available']==0 for v in approved.get('/api/toefl/profiles').json()['tasks'].values()));self.assertEqual(self.req('POST','/attempts',{'profile':'itp-l1','section':'structure'},approved).status_code,409)
    def test_approved_revocation(self):
        approved=TestClient(create_app(self.cdb,self.adb,'approved'));self.clients.append(approved);approved.post('/api/login',headers=H,json={'username':'student0','password':PASSWORD});item=BANK['ibt_response'][0]
        with connect(self.cdb) as db:
            sid=json.loads(db.execute('select payload_json from draft_items where id=?',(item,)).fetchone()[0])['stimulus_id']
            for ident in [item,sid]:
                for dim in ['rights','pedagogy']:governance.decide(db,'draft',ident,dim,'approved','fixture-'+dim,'synthetic test only')
        d=self.start('ibt-2026','listening','ibt_response',approved);self.assertEqual(len(d['items']),1)
        with connect(self.cdb) as db:governance.decide(db,'draft',sid,'rights','rejected','fixture-rights','synthetic revocation')
        self.assertEqual(approved.get('/api/toefl/attempts/'+d['id']).status_code,409)
    def test_speaking_is_self_review(self):
        d=self.start('ibt-2026','speaking');self.assertEqual(self.answer(d,value='Spoken response notes').status_code,200);r=self.req('POST','/attempts/'+d['id']+'/finish').json();self.assertIsNone(r['summary']['accuracy']);self.assertEqual(r['summary']['subjective_submitted'],1);self.assertIsNone(r['feedback'][d['items'][0]['id']]['correct']);self.assertFalse(r['official_score'])
if __name__=='__main__':unittest.main()
