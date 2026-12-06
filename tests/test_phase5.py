"""IELTS contract and real ASGI integration, with isolated fixture databases."""
import json,tempfile,unittest,wave
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from englishpro.app import create_app
from englishpro.core import ROOT,connect,migrate,create_user
from englishpro.ielts import BANK,TASKS,PROFILES
from englishpro.ielts_seed import install
from englishpro.toefl_seed import install as install_toefl
from englishpro.learning import validate,check_response
from englishpro.catalog import Catalog
import collect,port_data,governance
H={'X-EnglishPro':'1'};PASSWORD='phase-five-test-password'
class IELTSContent(unittest.TestCase):
    def test_profiles_shared_and_distinct(self):
        a,g=[PROFILES[x]['sections'] for x in ('academic','general')]
        self.assertEqual(set(a),{'reading','listening','writing','speaking'})
        self.assertEqual(a['listening'],g['listening']);self.assertEqual(a['speaking'],g['speaking'])
        for s in ('reading','writing'):self.assertFalse(set(a[s]['task_groups'])&set(g[s]['task_groups']))
        self.assertEqual([a[s]['official_items'] for s in ('listening','reading','writing')],[40,40,2]);self.assertEqual(a['speaking']['official_minutes'],'11–14')
    def test_seed_and_private_data(self):
        with connect(ROOT/'output/content.sqlite',True) as db:
            cat=Catalog(ROOT/'output/content.sqlite','preview');self.assertEqual(db.execute("select count(*) from draft_items where id like 'p5-%'").fetchone()[0],78)
            self.assertEqual(len(BANK),38);self.assertEqual(sum(map(len,BANK.values())),60)
            for group,ids in BANK.items():
                for id in ids:
                    i=cat.get(id);p=json.loads(db.execute('select payload_json from draft_items where id=?',(id,)).fetchone()[0]);self.assertEqual((i['skill'],p['exercise_type']),TASKS[group][1:]);self.assertEqual(p['unit'],group);validate('exercise',i['skill'],'IELTS',p,db);self.assertFalse({'key','explanation'}&set(i['payload']))
                    if 'key' in p:self.assertTrue(check_response(p,p['key'][0] if p['exercise_type'] in ('cloze','short_answer') else p['key'],True)['correct'])
                    if i['skill']=='listening':
                        self.assertNotIn('text',i['stimulus']['payload']);path=cat.media(i['stimulus']['id']);self.assertTrue(path)
                        with wave.open(str(path)) as w:self.assertGreater(w.getnframes(),0)
            self.assertEqual(db.execute('select count(*) from reviewed_drafts').fetchone()[0],0)
    def test_visual_stimuli(self):
        cat=Catalog(ROOT/'output/content.sqlite','preview');visuals=[]
        for id in BANK['ac_w1']:
            i=cat.get(id);v=i['stimulus']['payload']['visual'];visuals.append(v['kind']);self.assertIn('illustrative',i['stimulus']['payload']['text'])
        self.assertEqual(set(visuals),{'bar','grid','flow'});self.assertEqual(cat.get(BANK['li_map'][0])['stimulus']['payload']['visual']['kind'],'grid')
    def test_multiselect_validation(self):
        p=dict(title='Example',unit='x',level='development',exercise_type='multi_select',stem='Select two',options=['a','b','c','d'],select_count=2,key=[0,2],explanation='Example')
        validate('exercise','reading','IELTS',p);self.assertTrue(check_response(p,[2,0],True)['correct']);self.assertFalse(check_response(p,[1,0],True)['correct'])
        for v in ([0,0],[0],[0,4],[True,2],'0,2'):self.assertRaises(ValueError,check_response,p,v,True)
        for bad in ([0,0],[0,4],[0],['0',2]):self.assertRaises(ValueError,validate,'exercise','reading','IELTS',{**p,'key':bad})
    def test_export(self):
        d=json.loads((ROOT/'output/preview/learner.json').read_text());self.assertEqual(len([i for i in d['items'] if not i['id'].startswith(('p6-','p7-'))]),651)
        for i in d['items']:
            if i['id'].startswith('p5-'):
                self.assertFalse({'key','explanation'}&set(i['payload']))
                if i['kind']=='transcript':self.assertNotIn('text',i['payload'])
    def test_rebuild_install_archive(self):
        with tempfile.TemporaryDirectory() as t,connect(Path(t)/'content.sqlite') as db:
            collect.setup(db);port_data.rebuild(db);install(db);install(db);id=BANK['ac_mcq'][0];db.execute('delete from draft_items where id=?',(id,));db.execute('insert into author_revisions(item_id,action,snapshot,actor,at) values(?,?,?,?,?)',(id,'archive','{}','fixture',1));db.commit();port_data.rebuild(db);install(db);self.assertEqual(db.execute("select count(*) from draft_items where id like 'p5-%'").fetchone()[0],77);self.assertEqual(db.execute('select count(*) from draft_items where id=?',(id,)).fetchone()[0],0)
    def test_v3_migration_preserves_toefl(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'app.sqlite';migrate(p)
            with connect(p) as db:
                uid=create_user(db,'learner','Learner',PASSWORD);db.execute("insert into toefl_attempts(id,user_id,mode,profile,version,section,slots,answers,started_at,deadline,state) values(?,?,?,?,?,?,?,?,?,?,?)",('old',uid,'preview','itp-l1','v','reading','[]','{}',1,2,'active'));db.execute('drop table ielts_attempts');db.execute('pragma user_version=3')
            migrate(p);migrate(p)
            with connect(p) as db:self.assertEqual(db.execute('pragma user_version').fetchone()[0],7);self.assertEqual(db.execute('select id from toefl_attempts').fetchone()[0],'old');self.assertEqual(db.execute('select count(*) from users').fetchone()[0],1);self.assertEqual(db.execute('pragma foreign_key_check').fetchall(),[])
class IELTSIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.cdb=Path(self.tmp.name)/'content.sqlite';self.adb=Path(self.tmp.name)/'app.sqlite'
        with connect(self.cdb) as db:collect.setup(db);port_data.rebuild(db);install_toefl(db);install(db)
        self.app=create_app(self.cdb,self.adb,'preview');self.clients=[TestClient(self.app),TestClient(self.app)]
        for i,c in enumerate(self.clients):self.assertEqual(c.post('/api/register',headers=H,json={'username':f'ieltsstudent{i}','display_name':'Student','password':PASSWORD}).status_code,201)
        self.c=self.clients[0]
    def tearDown(self):
        for c in self.clients:c.close()
        self.tmp.cleanup()
    def req(self,method,path,data=None,c=None,exam='ielts'):
        c=self.c if c is None else c;return c.request(method,'/api/'+exam+path,json=data,headers={**H,'X-CSRF-Token':c.get('/api/me').json()['csrf']})
    def start(self,profile='academic',section='reading',task=None,c=None):
        r=self.req('POST','/attempts',dict(profile=profile,section=section,task=task),c);self.assertEqual(r.status_code,201,r.text);return r.json()
    def answer(self,d,i=0,value=None,c=None):
        item=d['items'][i]
        if value is None:
            with connect(self.cdb,True) as db:p=json.loads(db.execute('select payload_json from draft_items where id=?',(item['id'],)).fetchone()[0]);value=p.get('key','My reflection or written response.');value=value[0] if p['exercise_type'] in ('cloze','short_answer') else value
        return self.req('PUT','/attempts/'+d['id']+'/response',{'item_id':item['id'],'response':value},c)
    def finish(self,d,c=None):return self.req('POST','/attempts/'+d['id']+'/finish',c=c)
    def test_all_8_sections_and_38_tasks(self):
        used=set()
        for prof,p in PROFILES.items():
            for sec,s in p['sections'].items():
                d=self.start(prof,sec);self.assertEqual({i['task'] for i in d['items']},set(s['task_groups']));self.assertIsNone(d['feedback']);self.assertEqual(self.answer(d).status_code,200);r=self.finish(d);self.assertEqual(r.status_code,200,r.text);self.assertFalse(r.json()['official_score'])
                for group in s['task_groups']:
                    if group in used:continue
                    used.add(group);d=self.start(prof,sec,group);self.assertEqual({i['task'] for i in d['items']},{group});self.assertEqual(self.answer(d).status_code,200);r=self.finish(d);self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['summary']['answered'],1)
        self.assertEqual(used,set(TASKS))
    def test_invalid_profile_task_and_csrf(self):
        with TestClient(self.app) as anonymous:self.assertEqual(anonymous.get('/api/ielts/profiles').status_code,401)
        self.assertEqual(self.c.post('/api/ielts/attempts',headers=H,json={'profile':'academic','section':'reading'}).status_code,403)
        for p,s,t in [('academic','reading','gt_mcq'),('general','writing','ac_w1'),('ibt-2026','reading',None),('academic','structure',None)]:self.assertEqual(self.req('POST','/attempts',dict(profile=p,section=s,task=t)).status_code,400)
    def test_score_resume_clear_idempotent(self):
        d=self.start(task='ac_multiple');id=d['id'];self.assertEqual(self.answer(d,value=[2,0]).status_code,200);self.assertEqual(self.answer(d,value=[0,0]).status_code,400);r=self.c.get('/api/ielts/attempts/'+id).json();self.assertEqual(r['answers'][d['items'][0]['id']],[2,0]);self.assertIsNone(r['feedback']);self.assertEqual(r['deadline'],d['deadline']);self.assertEqual(self.req('POST','/attempts',{'profile':'general','section':'reading'}).status_code,409)
        self.assertEqual(self.req('PUT','/attempts/'+id+'/response',{'item_id':d['items'][0]['id'],'response':None}).status_code,200);self.assertEqual(self.c.get('/api/ielts/attempts/'+id).json()['answers'],{});self.assertEqual(self.answer(d).status_code,200);r=self.finish(d).json();self.assertEqual(r['summary']['accuracy'],100);self.assertEqual(self.finish(d).json()['summary'],r['summary']);self.assertEqual(self.answer(d).status_code,409)
    def test_timer_and_expiry(self):
        d=self.start(task='ac_information');self.assertEqual(self.answer(d).status_code,200)
        with patch('englishpro.toefl.time.time',return_value=d['deadline']+1):
            self.assertEqual(self.answer(d,1).status_code,409);r=self.c.get('/api/ielts/attempts/'+d['id']).json();self.assertEqual(r['summary']['reason'],'expired');self.assertEqual(r['summary']['answered'],1);self.assertEqual(r['summary']['objective_total'],3)
    def test_isolation_and_toefl_independence(self):
        d=self.start();other=self.clients[1];self.assertEqual(other.get('/api/ielts/attempts/'+d['id']).status_code,404);self.assertEqual(self.answer(d,c=other).status_code,404);self.assertEqual(self.finish(d,other).status_code,404);self.assertEqual(other.get('/api/ielts/attempts').json()['items'],[]);self.assertEqual(self.c.get('/api/toefl/attempts/'+d['id']).status_code,404);self.assertEqual(self.req('POST','/attempts',{'profile':'itp-l1','section':'structure'},exam='toefl').status_code,201)
    def test_writing_speaking_prompt_sampling_and_timing(self):
        for task,seconds in [('ac_w1',1200),('ac_w2',2400)]:
            d=self.start(section='writing',task=task);self.assertEqual(len(d['items']),1);self.assertLessEqual(abs(d['deadline']-d['server_now']-seconds),1);self.assertEqual(self.answer(d).status_code,200);r=self.finish(d).json();self.assertIsNone(r['summary']['accuracy']);self.assertEqual(r['summary']['subjective_submitted'],1);self.assertEqual(len(r['feedback'][d['items'][0]['id']]['rubric']),4);self.assertEqual(r['feedback'][d['items'][0]['id']]['word_count'],5);self.assertEqual(r['feedback'][d['items'][0]['id']]['minimum_words'],150 if task.endswith('_w1') else 250);self.assertFalse(r['feedback'][d['items'][0]['id']]['meets_word_target'])
        for sec,n in [('writing',2),('speaking',3)]:
            d=self.start('general',sec);self.assertEqual(len(d['items']),n);self.assertEqual(self.finish(d).status_code,200)
    def test_revision_and_abandon(self):
        d=self.start(task='ac_mcq');sid=d['items'][0]['stimulus']['id']
        with connect(self.cdb) as db:db.execute("update draft_items set origin='revised' where id=?",(sid,))
        self.assertEqual(self.c.get('/api/ielts/attempts/'+d['id']).status_code,409);self.assertEqual(self.answer(d).status_code,409);self.assertEqual(self.req('POST','/attempts/'+d['id']+'/abandon').status_code,200);self.start()
    def test_approved_gate_and_revocation(self):
        approved=TestClient(create_app(self.cdb,self.adb,'approved'));self.clients.append(approved);approved.post('/api/login',headers=H,json={'username':'ieltsstudent0','password':PASSWORD});self.assertTrue(all(v['available']==0 for v in approved.get('/api/ielts/profiles').json()['tasks'].values()));self.assertEqual(self.req('POST','/attempts',{'profile':'academic','section':'reading'},approved).status_code,409)
        item=BANK['li_map'][0]
        with connect(self.cdb) as db:
            sid=json.loads(db.execute('select payload_json from draft_items where id=?',(item,)).fetchone()[0])['stimulus_id']
            for ident in [item,sid]:
                for dim in ['rights','pedagogy']:governance.decide(db,'draft',ident,dim,'approved','fixture-'+dim,'synthetic test only')
        d=self.start('academic','listening','li_map',approved);self.assertEqual(len(d['items']),1);self.assertEqual(self.c.get('/api/ielts/attempts/'+d['id']).status_code,404)
        with connect(self.cdb) as db:governance.decide(db,'draft',sid,'rights','rejected','fixture-rights','synthetic revocation')
        self.assertEqual(approved.get('/api/ielts/attempts/'+d['id']).status_code,409)
    def test_cms_seed_identity_and_review_invalidation(self):
        with connect(self.adb) as db:create_user(db,'ieltsadmin','Admin',PASSWORD,'admin')
        admin=TestClient(self.app);self.clients.append(admin);admin.post('/api/login',headers=H,json={'username':'ieltsadmin','password':PASSWORD});item=BANK['ac_mcq'][0]
        with connect(self.cdb,True) as db:p=json.loads(db.execute('select payload_json from draft_items where id=?',(item,)).fetchone()[0])
        rows=admin.get('/api/admin/authoring',params={'q':p['stem']}).json()['items'];r=next(x for x in rows if x['id']==item);headers={**H,'X-CSRF-Token':admin.get('/api/me').json()['csrf']};base={k:r[k] for k in ('kind','skill','exam_scope','payload','revision')}
        self.assertEqual(admin.put('/api/admin/authoring/'+item,headers=headers,json={**base,'payload':{**p,'unit':'gt_mcq'}}).status_code,400)
        self.assertEqual(admin.put('/api/admin/authoring/'+item,headers=headers,json={**base,'payload':{**p,'explanation':'Paragraph A describes the outcome measured.'}}).status_code,200)
        response=self.c.get('/api/catalog/'+item);self.assertEqual(response.status_code,200);self.assertNotEqual(response.json()['revision'],r['revision'])
if __name__=='__main__':unittest.main()
