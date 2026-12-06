import json,sqlite3,tempfile,unittest,shutil
from pathlib import Path
from fastapi.testclient import TestClient
from englishpro.app import create_app
from englishpro.core import ROOT,connect,create_user,migrate
from englishpro.learning import validate,check_response,install_seed
import collect,port_data,governance,export_app
PASSWORD='example-pass-1234';HEADER={'X-EnglishPro':'1'}
class LearningUnitTests(unittest.TestCase):
    def test_all_seed_items_valid(self):
        data=json.loads((ROOT/'data/phase3_items.json').read_text());self.assertEqual(len(data),66)
        with connect(ROOT/'output/content.sqlite',True) as db:
            for i in data:
                validate(i['kind'],i['skill'],i['exam_scope'],i['payload'],db)
                p=i['payload']
                if i['kind']=='exercise' and 'key' in p:
                    response=p['key'][0] if p['exercise_type'] in ('cloze','short_answer') else p['key'];self.assertTrue(check_response(p,response,True)['correct'],i['id'])
    def test_wrong_and_case_normalization(self):
        p={'exercise_type':'cloze','key':['Decision'],'explanation':'Noun form'};self.assertTrue(check_response(p,'  DECISION ',True)['correct']);self.assertFalse(check_response(p,'decide',True)['correct'])
    def test_reorder_invalid(self):
        p={'exercise_type':'reorder','tokens':['x','y','z'],'key':[0,1,2],'explanation':'x'}
        for val in ([0,0,2],[0,1],[0,1,3],[False,1,2]):
            with self.assertRaises(ValueError):check_response(p,val,True)
    def test_matching_wrong_but_valid(self):
        p={'exercise_type':'matching','left':['a','b'],'right':['x','y'],'key':[0,1],'explanation':'x'};self.assertFalse(check_response(p,[1,0],True)['correct'])
    def test_subjective_no_score(self):
        for t in ('essay','speaking'):
            p={'exercise_type':t,'rubric':['Clear idea','Example']};self.assertIsNone(check_response(p,'My answer',True)['correct']);self.assertRaises(ValueError,check_response,p,'  ',True)
    def test_validator_rejects_leaked_key_and_duplicate_options(self):
        base=dict(title='Title',unit='Unit',level='foundation',stem='Choose',exercise_type='mcq',options=['same',' SAME '],key=0,explanation='Reason')
        self.assertRaises(ValueError,validate,'exercise','grammar','shared',base);base['options']=['a','b'];base['extra']='secret';self.assertRaises(ValueError,validate,'exercise','grammar','shared',base)
    def test_validator_subjective_key_rejected(self):
        self.assertRaises(ValueError,validate,'exercise','writing','shared',dict(title='T',unit='U',level='foundation',stem='Write',exercise_type='essay',rubric=['one','two'],key=1))
    def test_release_inventory(self):
        with connect(ROOT/'output/content.sqlite',True) as d:
            self.assertEqual(d.execute("SELECT count(*) FROM draft_items WHERE id NOT LIKE 'p4-%' AND id NOT LIKE 'p5-%' AND id NOT LIKE 'p6-%' AND id NOT LIKE 'p7-%'").fetchone()[0],489);self.assertEqual(d.execute('SELECT count(*) FROM reviewed_drafts').fetchone()[0],0);self.assertEqual(d.execute("SELECT count(*) FROM author_revisions WHERE item_id LIKE 'p3-%'").fetchone()[0],66)
    def test_export_private(self):
        pub=json.loads((ROOT/'output/preview/learner.json').read_text());private=json.loads((ROOT/'output/preview/server_private.json').read_text())
        for i in pub['items']:
            if i['kind']=='exercise':
                self.assertNotIn('key',i['payload']);self.assertNotIn('explanation',i['payload']);self.assertEqual(i['id'] in private['answers'],i['payload']['exercise_type'] not in ('essay','speaking'))
class LearningIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name);self.cdb=self.p/'content.sqlite';self.adb=self.p/'app.sqlite'
        with connect(self.cdb) as db:collect.setup(db);port_data.rebuild(db);install_seed(db)
        self.app=create_app(self.cdb,self.adb,'preview');self.clients={}
        with connect(self.adb) as db:
            for name,role in [('student','learner'),('other','learner'),('admin','admin'),('rights','rights_reviewer'),('pedagogy','pedagogy_reviewer')]:create_user(db,name,name,PASSWORD,role)
        for name in ('student','other','admin','rights','pedagogy'):
            c=TestClient(self.app);self.assertEqual(c.post('/api/login',headers=HEADER,json={'username':name,'password':PASSWORD}).status_code,200);self.clients[name]=c
    def tearDown(self):
        for c in self.clients.values():c.close()
        self.tmp.cleanup()
    def req(self,who,method,path,data=None,client=None):
        c=client or self.clients[who];h={**HEADER,'X-CSRF-Token':c.get('/api/me').json()['csrf']};return c.request(method,path,headers=h,json=data) if data is not None else c.request(method,path,headers=h)
    def start(self,id='p3-002',who='student',client=None):
        r=self.req(who,'POST','/api/learning/sessions',{'item_id':id},client);self.assertEqual(r.status_code,201,r.text);return r.json()['id']
    def author(self,id='p3-002'):
        r=self.clients['admin'].get('/api/admin/authoring?q='+('schedule' if id=='p3-002' else '')).json();return next(i for i in r['items'] if i['id']==id)
    def review(self,who,id,decision='approved',client=None):
        c=client or self.clients[who];r=next(i for i in c.get('/api/admin/review',params={'target_type':'draft','q':id}).json()['items'] if i['id']==id);return self.req(who,'POST','/api/admin/review',{'target_type':'draft','target_id':id,'dimension':who,'decision':decision,'revision':r['revision'],'evidence':'Synthetic integration fixture only'},c)
    def test_curriculum_track_and_progress(self):
        c=self.clients['student'];d=c.get('/api/learning/curriculum').json();self.assertEqual(len(d['units']),12);self.assertEqual(len({u['skill'] for u in d['units']}),6);self.assertTrue(all(u['completed']==0 for u in d['units']));self.req('student','PUT','/api/progress/p3-001',{'completed':True});self.assertEqual(c.get('/api/learning/curriculum').json()['units'][0]['completed'],1);self.assertEqual(self.clients['other'].get('/api/learning/curriculum').json()['units'][0]['completed'],0)
    def test_resume_autosave_submit_and_isolation(self):
        sid=self.start();path='/api/learning/sessions/'+sid;c=self.clients['student'];self.assertEqual(self.start(),sid);self.assertNotIn('key',c.get(path).json()['item']['payload']);self.assertEqual(self.req('other','PUT',path,{'response':1}).status_code,404);self.assertEqual(self.clients['other'].get(path).status_code,404);self.assertEqual(self.req('student','PUT',path,{'response':1}).status_code,200);self.assertEqual(c.get(path).json()['response'],1);self.assertIsNone(c.get(path).json()['result']);r=self.req('student','POST',path+'/submit',{'response':1});self.assertTrue(r.json()['correct']);self.assertEqual(self.req('student','POST',path+'/submit',{'response':1}).status_code,409);self.assertEqual(c.get('/api/dashboard').json()['learning']['submitted'],1);self.assertEqual(c.get('/api/learning/history').json()['items'][0]['id'],sid);self.assertNotEqual(self.start(),sid)
    def test_csrf_and_completion_bypass(self):
        c=self.clients['student'];self.assertEqual(c.post('/api/learning/sessions',headers=HEADER,json={'item_id':'p3-002'}).status_code,403);self.assertEqual(self.req('student','PUT','/api/progress/p3-002',{'completed':True}).status_code,400)
    def test_invalid_response_and_delete(self):
        sid=self.start();path='/api/learning/sessions/'+sid;self.assertEqual(self.req('student','PUT',path,{'response':99}).status_code,400);self.assertEqual(self.req('student','DELETE',path).status_code,200);self.assertEqual(self.clients['student'].get(path).status_code,404)
    def test_author_role_validation_revision_and_session_invalidation(self):
        i=self.author();p={k:i[k] for k in ('kind','skill','exam_scope','payload','revision')};path='/api/admin/authoring/'+i['id'];sid=self.start();self.assertEqual(self.req('student','PUT',path,p).status_code,403);bad=json.loads(json.dumps(p));bad['payload']['key']=100;self.assertEqual(self.req('admin','PUT',path,bad).status_code,400);p['payload']['explanation']='Updated explanation for the same correct answer.';self.assertEqual(self.req('admin','PUT',path,p).status_code,200);self.assertEqual(self.req('admin','PUT',path,p).status_code,409);self.assertEqual(self.clients['student'].get('/api/learning/sessions/'+sid).status_code,409);self.assertEqual(len(self.clients['admin'].get(path+'/history').json()['items']),2)
    def test_create_archive_rebuild_preservation(self):
        p={'kind':'lesson','skill':'grammar','exam_scope':'shared','payload':{'title':'New reviewed-in-future lesson','body':'Example body','level':'extension','unit':'New unit'}};r=self.req('admin','POST','/api/admin/authoring',p);self.assertEqual(r.status_code,201,r.text);id=r.json()['id'];self.assertEqual(self.clients['student'].get('/api/catalog/'+id).status_code,200);self.assertEqual(self.req('admin','POST','/api/admin/authoring',p).status_code,409)
        with connect(self.cdb) as db:port_data.rebuild(db);install_seed(db)
        i=self.clients['student'].get('/api/catalog/'+id).json();self.assertEqual(self.req('admin','DELETE','/api/admin/authoring/'+id,{'revision':i['revision']}).status_code,200)
        with connect(self.cdb) as db:port_data.rebuild(db);install_seed(db)
        self.assertEqual(self.clients['student'].get('/api/catalog/'+id).status_code,404)
    def test_approved_gates_and_revocation(self):
        approved=TestClient(create_app(self.cdb,self.adb,'approved'));approved.post('/api/login',headers=HEADER,json={'username':'student','password':PASSWORD});self.assertEqual(approved.get('/api/learning/curriculum').json()['units'],[]);self.assertEqual(self.req('student','POST','/api/learning/sessions',{'item_id':'p3-002'},approved).status_code,404)
        self.assertEqual(self.review('rights','p3-002').status_code,200);self.assertEqual(self.review('pedagogy','p3-002').status_code,200);sid=self.start(client=approved);self.assertEqual(self.clients['student'].get('/api/learning/sessions/'+sid).status_code,404);self.assertEqual(self.review('rights','p3-002','rejected').status_code,200);self.assertEqual(approved.get('/api/learning/sessions/'+sid).status_code,404);approved.close()
    def test_listening_stimulus_review(self):
        with connect(self.cdb,True) as db:r=db.execute("select id,json_extract(payload_json,'$.stimulus_id') from draft_items where kind='exercise' and skill='listening' limit 1").fetchone();id,stim=r
        approved=TestClient(create_app(self.cdb,self.adb,'approved'));approved.post('/api/login',headers=HEADER,json={'username':'student','password':PASSWORD})
        for name in ('rights','pedagogy'):self.assertEqual(self.review(name,id).status_code,200)
        self.assertEqual(approved.get('/api/catalog/'+id).status_code,404)
        for name in ('rights','pedagogy'):self.assertEqual(self.review(name,stim).status_code,200)
        sid=self.start(id,client=approved);d=approved.get('/api/learning/sessions/'+sid).json();self.assertNotIn('text',d['item']['stimulus']['payload']);self.assertNotIn('key',d['item']['payload']);self.assertEqual(approved.get('/api/media/'+stim).status_code,200);approved.close()
    def test_generator_author_input_and_validation(self):
        d=dict(skill='grammar',exam_scope='shared',unit='New unit',level='foundation',sentence='The files ___ ready.',answer='are',distractors=['is','was','be'],explanation='The plural subject takes are.')
        self.assertEqual(self.req('student','POST','/api/admin/generate',d).status_code,403)
        r=self.req('admin','POST','/api/admin/generate',d);self.assertEqual(r.status_code,200,r.text);p=r.json()['payload'];self.assertEqual(p['options'][p['key']],'are');self.assertEqual(self.req('admin','POST','/api/admin/authoring',r.json()).status_code,201);d['distractors'][0]='are';self.assertEqual(self.req('admin','POST','/api/admin/generate',d).status_code,400)
    def test_all_types_via_api(self):
        with connect(self.cdb,True) as db:rows=db.execute("select id,payload_json from draft_items where kind='exercise' group by json_extract(payload_json,'$.exercise_type')").fetchall()
        self.assertEqual(len(rows),8)
        for row in rows:
            p=json.loads(row['payload_json']);t=p['exercise_type'];v=p.get('key','My written reflection');v=v[0] if t in ('cloze','short_answer') else v;sid=self.start(row['id']);r=self.req('student','POST','/api/learning/sessions/'+sid+'/submit',{'response':v});self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['correct'],None if t in ('essay','speaking') else True)
if __name__=='__main__':unittest.main()
