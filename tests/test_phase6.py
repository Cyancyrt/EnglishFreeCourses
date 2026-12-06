"""TOEIC tests: real content, API transactions, permissions, migration and UI data contract."""
import json,tempfile,unittest,wave
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from englishpro.app import create_app
from englishpro.core import ROOT,connect,migrate,create_user
from englishpro.toeic import BANK,TASKS,PROFILES
from englishpro.toeic_seed import install
from englishpro.toefl_seed import install as install_toefl
from englishpro.ielts_seed import install as install_ielts
from englishpro.learning import validate,check_response
from englishpro.catalog import Catalog
import collect,port_data,governance
H={'X-EnglishPro':'1'};PASSWORD='phase-six-test-password'
class TOEICContent(unittest.TestCase):
    def test_profiles(self):
        self.assertEqual(set(PROFILES),{'lr','speaking','writing'})
        self.assertEqual([s['official_items'] for p in PROFILES.values() for s in p['sections'].values()],[100,100,11,8]);self.assertEqual([s['official_minutes'] for p in PROFILES.values() for s in p['sections'].values()],[45,75,20,60]);self.assertEqual(len(TASKS),17)
    def test_seed_and_actual_audio(self):
        with connect(ROOT/'output/content.sqlite',True) as db:
            cat=Catalog(ROOT/'output/content.sqlite','preview');self.assertEqual(db.execute("select count(*) from draft_items where id like 'p6-%'").fetchone()[0],95);self.assertEqual(sum(map(len,BANK.values())),62)
            for group,ids in BANK.items():
                for id in ids:
                    i=cat.get(id);p=json.loads(db.execute('select payload_json from draft_items where id=?',(id,)).fetchone()[0]);self.assertEqual((i['skill'],p['exercise_type']),TASKS[group][1:]);self.assertEqual(p['unit'],group);validate('exercise',i['skill'],'TOEIC',p,db);self.assertFalse({'key','explanation'}&set(i['payload']))
                    if 'key' in p:self.assertTrue(check_response(p,p['key'],True)['correct'])
                    if i['skill']=='listening':
                        self.assertNotIn('text',i['stimulus']['payload']);path=cat.media(i['stimulus']['id']);self.assertTrue(path)
                        with wave.open(str(path)) as w:self.assertGreater(w.getnframes(),0)
            self.assertEqual(db.execute('select count(*) from reviewed_drafts').fetchone()[0],0)
    def test_picture_and_documents(self):
        cat=Catalog(ROOT/'output/content.sqlite','preview')
        self.assertEqual({cat.get(id)['stimulus']['payload']['visual']['scene'] for id in BANK['p1']},{'office','warehouse','cafe'})
        for id in BANK['p1']+BANK['p2']:self.assertEqual(cat.get(id)['payload']['options'],list('ABCD' if id in BANK['p1'] else 'ABC'))
        for group,count in [('p7_double',2),('p7_triple',3)]:self.assertEqual(cat.get(BANK[group][0])['stimulus']['payload']['text'].count('DOCUMENT '),count)
        self.assertEqual(len(BANK['wr_picture']),5);self.assertEqual(len(BANK['sp_info']),3)
    def test_export(self):
        d=json.loads((ROOT/'output/preview/learner.json').read_text());self.assertEqual(len([i for i in d['items'] if not i['id'].startswith('p7-')]),746)
        for i in d['items']:
            if i['id'].startswith('p6-'):
                self.assertFalse({'key','explanation'}&set(i['payload']))
                if i['kind']=='transcript':self.assertNotIn('text',i['payload'])
    def test_rebuild_install_archive(self):
        with tempfile.TemporaryDirectory() as t,connect(Path(t)/'content.sqlite') as db:
            collect.setup(db);port_data.rebuild(db);install(db);install(db);id=BANK['p5'][0];db.execute('delete from draft_items where id=?',(id,));db.execute('insert into author_revisions(item_id,action,snapshot,actor,at) values(?,?,?,?,?)',(id,'archive','{}','fixture',1));db.commit();port_data.rebuild(db);install(db);self.assertEqual(db.execute("select count(*) from draft_items where id like 'p6-%'").fetchone()[0],94)
    def test_v4_migration_preserves_ielts(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'app.sqlite';migrate(p)
            with connect(p) as db:
                uid=create_user(db,'learner','Learner',PASSWORD);db.execute("insert into ielts_attempts(id,user_id,mode,profile,version,section,slots,answers,started_at,deadline,state) values(?,?,?,?,?,?,?,?,?,?,?)",('old',uid,'preview','academic','v','reading','[]','{}',1,2,'active'));db.execute('drop table toeic_attempts');db.execute('pragma user_version=4')
            migrate(p);migrate(p)
            with connect(p) as db:self.assertEqual(db.execute('pragma user_version').fetchone()[0],7);self.assertEqual(db.execute('select id from ielts_attempts').fetchone()[0],'old');self.assertEqual(db.execute('select count(*) from users').fetchone()[0],1);self.assertEqual(db.execute('pragma foreign_key_check').fetchall(),[])
class TOEICIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.cdb=Path(self.tmp.name)/'content.sqlite';self.adb=Path(self.tmp.name)/'app.sqlite'
        with connect(self.cdb) as db:collect.setup(db);port_data.rebuild(db);install_toefl(db);install_ielts(db);install(db)
        self.app=create_app(self.cdb,self.adb,'preview');self.clients=[TestClient(self.app),TestClient(self.app)]
        for i,c in enumerate(self.clients):self.assertEqual(c.post('/api/register',headers=H,json={'username':f'toeicstudent{i}','display_name':'Student','password':PASSWORD}).status_code,201)
        self.c=self.clients[0]
    def tearDown(self):
        for c in self.clients:c.close()
        self.tmp.cleanup()
    def req(self,method,path,data=None,c=None,exam='toeic'):
        c=self.c if c is None else c;return c.request(method,'/api/'+exam+path,json=data,headers={**H,'X-CSRF-Token':c.get('/api/me').json()['csrf']})
    def start(self,profile='lr',section='reading',task=None,c=None):
        r=self.req('POST','/attempts',dict(profile=profile,section=section,task=task),c);self.assertEqual(r.status_code,201,r.text);return r.json()
    def answer(self,d,i=0,value=None,c=None):
        item=d['items'][i]
        if value is None:
            with connect(self.cdb,True) as db:p=json.loads(db.execute('select payload_json from draft_items where id=?',(item['id'],)).fetchone()[0]);value=p.get('key','My reflection or written response.')
        return self.req('PUT','/attempts/'+d['id']+'/response',{'item_id':item['id'],'response':value},c)
    def finish(self,d,c=None):return self.req('POST','/attempts/'+d['id']+'/finish',c=c)
    def test_all_sections_and_tasks(self):
        used=set()
        for prof,p in PROFILES.items():
            for sec,s in p['sections'].items():
                d=self.start(prof,sec);self.assertEqual({i['task'] for i in d['items']},set(s['task_groups']));self.assertIsNone(d['feedback']);self.assertEqual(self.answer(d).status_code,200);r=self.finish(d);self.assertEqual(r.status_code,200,r.text);self.assertFalse(r.json()['official_score'])
                for group in s['task_groups']:
                    used.add(group);d=self.start(prof,sec,group);self.assertEqual({i['task'] for i in d['items']},{group});self.assertEqual(self.answer(d).status_code,200);r=self.finish(d);self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['summary']['answered'],1)
        self.assertEqual(used,set(TASKS))
    def test_invalid_profile_task_and_csrf(self):
        with TestClient(self.app) as c:self.assertEqual(c.get('/api/toeic/profiles').status_code,401)
        self.assertEqual(self.c.post('/api/toeic/attempts',headers=H,json={'profile':'lr','section':'reading'}).status_code,403)
        for p,s,t in [('lr','reading','p1'),('writing','speaking','sp_read'),('academic','reading',None),('lr','structure',None)]:self.assertEqual(self.req('POST','/attempts',dict(profile=p,section=s,task=t)).status_code,400)
    def test_score_resume_clear_idempotent(self):
        d=self.start(task='p5');id=d['id'];self.assertEqual(self.answer(d,value=0).status_code,200);self.assertEqual(self.answer(d,value=9).status_code,400);r=self.c.get('/api/toeic/attempts/'+id).json();self.assertEqual(r['answers'][d['items'][0]['id']],0);self.assertIsNone(r['feedback']);self.assertEqual(r['deadline'],d['deadline']);self.assertEqual(self.req('POST','/attempts',{'profile':'lr','section':'reading'}).status_code,409)
        self.assertEqual(self.req('PUT','/attempts/'+id+'/response',{'item_id':d['items'][0]['id'],'response':None}).status_code,200);self.assertEqual(self.c.get('/api/toeic/attempts/'+id).json()['answers'],{});self.assertEqual(self.answer(d).status_code,200);r=self.finish(d).json();self.assertEqual(r['summary']['correct'],1);self.assertEqual(r['summary']['objective_total'],8);self.assertEqual(self.finish(d).json()['summary'],r['summary']);self.assertEqual(self.answer(d).status_code,409)
    def test_timer_and_expiry(self):
        d=self.start(task='p7_single');self.assertEqual(self.answer(d).status_code,200)
        with patch('englishpro.toefl.time.time',return_value=d['deadline']+1):
            self.assertEqual(self.answer(d,1).status_code,409);r=self.c.get('/api/toeic/attempts/'+d['id']).json();self.assertEqual(r['summary']['reason'],'expired');self.assertEqual(r['summary']['answered'],1);self.assertEqual(r['summary']['objective_total'],3)
    def test_isolation_and_other_exam_independence(self):
        d=self.start();other=self.clients[1];self.assertEqual(other.get('/api/toeic/attempts/'+d['id']).status_code,404);self.assertEqual(self.answer(d,c=other).status_code,404);self.assertEqual(self.finish(d,other).status_code,404);self.assertEqual(other.get('/api/toeic/attempts').json()['items'],[])
        for exam,prof in [('toefl','itp-l1'),('ielts','academic')]:
            self.assertEqual(self.c.get('/api/'+exam+'/attempts/'+d['id']).status_code,404);self.assertEqual(self.req('POST','/attempts',{'profile':prof,'section':'reading'},exam=exam).status_code,201)
    def test_writing_speaking_timing_and_review(self):
        for task,n,secs in [('wr_picture',5,480),('wr_request',2,1200),('wr_opinion',1,1800)]:
            d=self.start('writing','writing',task);self.assertEqual(len(d['items']),n);self.assertLessEqual(abs(d['deadline']-d['server_now']-secs),1);self.assertEqual(self.answer(d).status_code,200);r=self.finish(d).json();self.assertIsNone(r['summary']['accuracy']);self.assertEqual(r['summary']['subjective_submitted'],1)
            if task=='wr_opinion':self.assertEqual(r['feedback'][d['items'][0]['id']]['minimum_words'],300)
        for prof,n in [('speaking',11),('writing',8)]:
            d=self.start(prof,prof);self.assertEqual(len(d['items']),n);self.assertEqual(self.finish(d).status_code,200)
    def test_stimulus_revision_and_abandon(self):
        d=self.start(task='p7_single');sid=d['items'][0]['stimulus']['id']
        with connect(self.cdb) as db:db.execute("update draft_items set origin='revised' where id=?",(sid,))
        self.assertEqual(self.c.get('/api/toeic/attempts/'+d['id']).status_code,409);self.assertEqual(self.answer(d).status_code,409);self.assertEqual(self.req('POST','/attempts/'+d['id']+'/abandon').status_code,200)
    def test_approved_gate_and_revocation(self):
        approved=TestClient(create_app(self.cdb,self.adb,'approved'));self.clients.append(approved);approved.post('/api/login',headers=H,json={'username':'toeicstudent0','password':PASSWORD});self.assertTrue(all(v['available']==0 for v in approved.get('/api/toeic/profiles').json()['tasks'].values()));self.assertEqual(self.req('POST','/attempts',{'profile':'lr','section':'listening','task':'p1'},approved).status_code,409)
        item=BANK['p1'][0]
        with connect(self.cdb) as db:
            sid=json.loads(db.execute('select payload_json from draft_items where id=?',(item,)).fetchone()[0])['stimulus_id']
            for ident in [item,sid]:
                for dim in ['rights','pedagogy']:governance.decide(db,'draft',ident,dim,'approved','fixture-'+dim,'synthetic test only')
        d=self.start('lr','listening','p1',approved);self.assertEqual(len(d['items']),1);self.assertEqual(self.c.get('/api/toeic/attempts/'+d['id']).status_code,404)
        with connect(self.cdb) as db:governance.decide(db,'draft',sid,'rights','rejected','fixture-rights','synthetic revocation')
        self.assertEqual(approved.get('/api/toeic/attempts/'+d['id']).status_code,409)
    def test_audio_endpoint_and_no_key(self):
        d=self.start('lr','listening','p1');i=d['items'][0];self.assertNotIn('key',i['payload']);self.assertNotIn('text',i['stimulus']['payload']);url=i['stimulus']['payload']['media_url'];self.assertEqual(self.c.get(url).content[:4],b'RIFF')
        with TestClient(self.app) as c:self.assertEqual(c.get(url).status_code,401)
    def test_cms_task_identity(self):
        with connect(self.adb) as db:create_user(db,'toeicadmin','Admin',PASSWORD,'admin')
        admin=TestClient(self.app);self.clients.append(admin);admin.post('/api/login',headers=H,json={'username':'toeicadmin','password':PASSWORD});item=BANK['p5'][0]
        with connect(self.cdb,True) as db:p=json.loads(db.execute('select payload_json from draft_items where id=?',(item,)).fetchone()[0])
        rows=admin.get('/api/admin/authoring',params={'q':p['stem']}).json()['items'];r=next(x for x in rows if x['id']==item);headers={**H,'X-CSRF-Token':admin.get('/api/me').json()['csrf']};base={k:r[k] for k in ('kind','skill','exam_scope','payload','revision')}
        self.assertEqual(admin.put('/api/admin/authoring/'+item,headers=headers,json={**base,'payload':{**p,'unit':'p6'}}).status_code,400)
        self.assertEqual(admin.put('/api/admin/authoring/'+item,headers=headers,json={**base,'payload':{**p,'explanation':'By indicates a deadline.'}}).status_code,200)
        self.assertNotEqual(self.c.get('/api/catalog/'+item).json()['revision'],r['revision'])
if __name__=='__main__':unittest.main()
