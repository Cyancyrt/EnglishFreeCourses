import unittest,tempfile,sqlite3,pathlib,json,time
from fastapi.testclient import TestClient
from englishpro.app import create_app
from englishpro.core import ROOT,connect,migrate,create_user,password_hash,verify
from englishpro.catalog import Catalog
import collect,port_data,governance

PASSWORD='very-long-test-password'
HEADER={'X-EnglishPro':'1'}
class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=pathlib.Path(self.tmp.name);self.db=self.path/'app.sqlite';self.app=create_app(app_db=self.db,mode='preview');self.client=TestClient(self.app)
    def tearDown(self):self.client.close();self.tmp.cleanup()
    def register(self,name='student',client=None):
        c=client or self.client;r=c.post('/api/register',headers=HEADER,json={'username':name,'display_name':'Student '+name,'password':PASSWORD});self.assertEqual(r.status_code,201,r.text);return r.json()
    def mutate(self,method,path,data=None,client=None):
        c=client or self.client;u=c.get('/api/me').json();return c.request(method,path,headers={**HEADER,'X-CSRF-Token':u['csrf']},json=data)
    def login(self,name,client=None):
        c=client or self.client;r=c.post('/api/login',headers=HEADER,json={'username':name,'password':PASSWORD});self.assertEqual(r.status_code,200,r.text);return r.json()
    def test_health_and_static(self):
        self.assertEqual(self.client.get('/api/health').json()['status'],'ok');r=self.client.get('/');self.assertIn('EnglishPro',r.text);self.assertIn("script-src 'self'",r.headers['content-security-policy']);self.assertEqual(self.client.get('/assets/app.js').status_code,200)
        for path in ['/output/content.sqlite','/output/preview/server_private.json','/data/draft_items.json','/sources.json','/assets/../app.py','/docs']:self.assertEqual(self.client.get(path).status_code,404,path)
    def test_registration_session_logout(self):
        u=self.register();self.assertEqual(u['role'],'learner');self.assertNotIn('password_hash',u);self.assertIn('httponly',self.client.cookies.jar.__iter__().__next__()._rest.keys().__str__().lower());self.assertEqual(self.client.get('/api/me').json()['username'],'student');self.assertEqual(self.mutate('POST','/api/logout').status_code,200);self.assertEqual(self.client.get('/api/me').status_code,401);self.login('student')
    def test_password_not_plaintext(self):
        self.register();with_db=sqlite3.connect(self.db);hash_value=with_db.execute('select password_hash from users').fetchone()[0];with_db.close();self.assertNotIn(PASSWORD,hash_value);self.assertTrue(verify(PASSWORD,hash_value));self.assertNotEqual(password_hash(PASSWORD),hash_value)
    def test_duplicate_and_validation(self):
        self.register();r=self.client.post('/api/register',headers=HEADER,json={'username':'STUDENT','display_name':'x','password':PASSWORD});self.assertEqual(r.status_code,409);r=self.client.post('/api/register',headers=HEADER,json={'username':'other','display_name':'x','password':'weak','role':'admin'});self.assertEqual(r.status_code,422)
    def test_authentication_required(self):
        for url in ['/api/catalog','/api/catalog/lesson-001','/api/media/transcript-001','/api/dashboard','/api/vocabulary','/api/admin/users']:self.assertEqual(self.client.get(url).status_code,401,url)
    def test_csrf_origin_host(self):
        self.register();self.assertEqual(self.client.patch('/api/me',json={'display_name':'X','track':'IELTS'}).status_code,403);self.assertEqual(self.client.patch('/api/me',headers=HEADER,json={'display_name':'X','track':'IELTS'}).status_code,403);self.assertEqual(self.client.patch('/api/me',headers={**HEADER,'Origin':'https://evil.invalid','X-CSRF-Token':self.client.get('/api/me').json()['csrf']},json={'display_name':'X','track':'IELTS'}).status_code,403);self.assertEqual(self.client.get('/',headers={'Host':'evil.invalid'}).status_code,400)
    def test_catalog_pagination_filters_and_no_leak(self):
        self.register();r=self.client.get('/api/catalog?track=IELTS&kind=question&limit=5').json();self.assertEqual(len(r['items']),5);self.assertEqual(r['total'],117);self.assertTrue(all(i['exam_scope'] in ('IELTS','shared') for i in r['items']));self.assertNotEqual(r['items'],self.client.get('/api/catalog?track=IELTS&kind=question&limit=5&offset=5').json()['items']);self.assertEqual(self.client.get('/api/catalog?q=nonexistentzzz').json()['total'],0);self.assertIn('subject',self.client.get('/api/catalog/lesson-001').json()['payload']['body'].lower())
        for i in self.client.get('/api/catalog?kind=question&limit=100').json()['items']:self.assertNotIn('answer_index',i['payload']);self.assertNotIn('explanation',i['payload'])
        r=self.client.get('/api/catalog/question-019').json();self.assertEqual(r['stimulus']['kind'],'transcript');self.assertNotIn('text',r['stimulus']['payload']);self.assertNotIn('audio_path',r['stimulus']['payload']);self.assertEqual(self.client.get('/api/catalog?limit=101').status_code,422)
    def test_media_range(self):
        self.register();r=self.client.get('/api/media/transcript-001',headers={'Range':'bytes=0-15'});self.assertEqual(r.status_code,206);self.assertEqual(r.content[:4],b'RIFF');self.assertEqual(self.client.get('/api/media/lesson-001').status_code,404)
    def test_vocab(self):
        self.register();d=self.client.get('/api/vocabulary?q=analysis').json();self.assertEqual(d['items'][0]['word'],'analysis');self.assertTrue(d['items'][0]['entries']);self.assertIsNone(d['items'][0]['cefr']);self.assertEqual(self.client.get('/api/vocabulary').json()['total'],1000)
    def test_progress_isolation(self):
        self.register();r=self.mutate('PUT','/api/progress/lesson-001',{'saved':True,'completed':True});self.assertEqual(r.status_code,200);d=self.client.get('/api/dashboard').json();self.assertEqual(d['completed'],1);self.assertEqual(len(d['saved']),1)
        other=TestClient(self.app);self.register('other',other);self.assertEqual(other.get('/api/dashboard').json()['completed'],0);self.assertEqual(other.get('/api/catalog/lesson-001').json()['progress']['saved'],False);other.close();self.assertEqual(self.mutate('PUT','/api/progress/lesson-001',{'saved':False}).status_code,200);self.assertEqual(self.client.get('/api/dashboard').json()['completed'],1)
    def test_practice_submission(self):
        self.register();q=self.client.get('/api/catalog/question-001').json();self.assertEqual(self.mutate('POST','/api/practice/question-001/answer',{'choice':1,'revision':'0'*64}).status_code,409);self.assertEqual(self.mutate('POST','/api/practice/question-001/answer',{'choice':20,'revision':q['revision']}).status_code,400);self.assertEqual(self.mutate('PUT','/api/progress/question-001',{'completed':True}).status_code,400);r=self.mutate('POST','/api/practice/question-001/answer',{'choice':1,'revision':q['revision']});self.assertEqual(r.status_code,200);self.assertTrue(r.json()['correct']);self.assertIn('explanation',r.json());d=self.client.get('/api/dashboard').json();self.assertEqual(d['attempts'],{'total':1,'correct':1});self.assertEqual(d['completed'],1)
    def test_profile_and_password_revocation(self):
        self.register();other=TestClient(self.app);self.login('student',other);self.assertEqual(self.mutate('PATCH','/api/me',{'display_name':'New Name','track':'TOEIC'}).status_code,200);self.assertEqual(self.client.get('/api/me').json()['track'],'TOEIC');self.assertEqual(self.mutate('POST','/api/me/password',{'current':PASSWORD,'new':'new-password-123'}).status_code,200);self.assertEqual(other.get('/api/me').status_code,401);self.assertEqual(self.client.get('/api/me').status_code,200);other.close()
    def test_role_and_account_management(self):
        self.register();self.assertEqual(self.client.get('/api/admin/sources').status_code,403);self.assertEqual(self.client.get('/api/admin/review').status_code,403);self.assertEqual(self.client.get('/api/admin/users').status_code,403)
        with connect(self.db) as db:create_user(db,'admin','Admin',PASSWORD,'admin')
        admin=TestClient(self.app);self.login('admin',admin);r=self.mutate('POST','/api/admin/users',{'username':'reviewer','display_name':'Reviewer','password':PASSWORD,'role':'rights_reviewer'},admin);self.assertEqual(r.status_code,201);uid=self.client.get('/api/me').json()['id'];self.assertEqual(self.mutate('PATCH',f'/api/admin/users/{uid}',{'role':'learner','active':False},admin).status_code,200);self.assertEqual(self.client.get('/api/me').status_code,401);self.assertTrue(admin.get('/api/admin/audit').json()['items']);admin.close()
    def test_rate_limit(self):
        for _ in range(15):self.assertEqual(self.client.post('/api/login',headers=HEADER,json={'username':'missing','password':'x'}).status_code,401)
        self.assertEqual(self.client.post('/api/login',headers=HEADER,json={'username':'missing','password':'x'}).status_code,429)
    def test_migration_idempotent_and_audit_append_only(self):
        self.register();migrate(self.db)
        with connect(self.db) as db:
            self.assertEqual(db.execute('pragma user_version').fetchone()[0],7);self.assertEqual(db.execute('select count(*) from users').fetchone()[0],1)
            with self.assertRaises(sqlite3.IntegrityError):db.execute('delete from audit')
    def test_approved_default_blocks_enrollment(self):
        c=TestClient(create_app(app_db=self.db));self.assertFalse(c.get('/api/config').json()['registration_open']);self.assertEqual(c.post('/api/register',headers=HEADER,json={'username':'student','display_name':'Student','password':PASSWORD}).status_code,403);self.register();self.login('student',c);self.assertEqual(c.get('/api/catalog').json()['total'],0);self.assertEqual(c.get('/api/media/transcript-001').status_code,404);self.assertEqual(c.get('/api/vocabulary').json()['total'],0);c.close()
    def test_body_size_limit(self):
        r=self.client.post('/api/login',headers={**HEADER,'Content-Type':'application/json'},content=b'x'*33000);self.assertEqual(r.status_code,413)

class ReviewIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();p=pathlib.Path(self.tmp.name);self.cdb=p/'content.sqlite';self.adb=p/'app.sqlite';migrate(self.adb)
        with connect(self.cdb) as db:
            collect.setup(db);port_data.rebuild(db)
            src={'id':'fixture','name':'Fixture','kind':'vocabulary','license':'CC0-1.0','landing':'https://example.invalid','notes':'fixture only'};f=p/'fixture.csv';f.write_text('word,meaning\nriver,stream\n');collect.ingest(db,src,f);port_data.rebuild(db);self.raw_id=db.execute('select id from content').fetchone()[0]
        with connect(self.adb) as db:
            for name,role in [('rights','rights_reviewer'),('pedagogy','pedagogy_reviewer'),('student','learner'),('admin','admin')]:create_user(db,name,name,PASSWORD,role)
        self.app=create_app(self.cdb,self.adb,'approved');self.clients={}
        for name in ('rights','pedagogy','student','admin'):
            c=TestClient(self.app);r=c.post('/api/login',headers=HEADER,json={'username':name,'password':PASSWORD});self.assertEqual(r.status_code,200);self.clients[name]=c
    def tearDown(self):
        for c in self.clients.values():c.close()
        self.tmp.cleanup()
    def decide(self,name,dimension,id='lesson-001',target='draft',decision='approved',revision=None):
        c=self.clients[name];rows=c.get('/api/admin/review',params={'target_type':target,'q':id}).json()['items'];r=next(i for i in rows if i['id']==id);return c.post('/api/admin/review',headers={**HEADER,'X-CSRF-Token':c.get('/api/me').json()['csrf']},json={'target_type':target,'target_id':id,'dimension':dimension,'decision':decision,'revision':revision or r['revision'],'evidence':'Synthetic fixture review only'})
    def test_dual_review_live_revocation(self):
        student=self.clients['student'];self.assertEqual(student.get('/api/catalog/lesson-001').status_code,404);self.assertEqual(self.decide('rights','pedagogy').status_code,403);self.assertEqual(self.decide('admin','rights').status_code,403);self.assertEqual(self.decide('rights','rights').status_code,200);self.assertEqual(student.get('/api/catalog/lesson-001').status_code,404);self.assertEqual(self.decide('pedagogy','pedagogy').status_code,200);self.assertEqual(student.get('/api/catalog/lesson-001').status_code,200);self.assertEqual(student.get('/api/catalog').json()['total'],1);self.assertTrue(student.get('/api/config').json()['registration_open']);self.assertEqual(self.decide('rights','rights',decision='rejected').status_code,200);self.assertEqual(student.get('/api/catalog/lesson-001').status_code,404)
    def test_stale_review_and_raw_approval(self):
        self.assertEqual(self.decide('rights','rights',revision='0'*64).status_code,409);self.assertEqual(self.decide('rights','rights',id=self.raw_id,target='raw').status_code,200);self.assertEqual(self.decide('pedagogy','pedagogy',id=self.raw_id,target='raw').status_code,200);r=self.clients['student'].get('/api/catalog/'+self.raw_id);self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['license'],'CC0-1.0');self.assertEqual(self.clients['student'].get('/api/catalog?q=river').json()['total'],1)
    def test_question_requires_stimulus_and_review(self):
        student=self.clients['student']
        for name in ('rights','pedagogy'):self.assertEqual(self.decide(name,name,id='question-019').status_code,200)
        self.assertEqual(student.get('/api/catalog/question-019').status_code,404)
        for name in ('rights','pedagogy'):self.assertEqual(self.decide(name,name,id='transcript-001').status_code,200)
        self.assertEqual(student.get('/api/catalog/question-019').status_code,200);self.assertEqual(student.get('/api/media/transcript-001').status_code,200)
        self.assertEqual(self.decide('rights','rights',id='transcript-001',decision='rejected').status_code,200);self.assertEqual(student.get('/api/catalog/question-019').status_code,404);self.assertEqual(student.get('/api/media/transcript-001').status_code,404)
    def test_mode_separation(self):
        preview=TestClient(create_app(self.cdb,self.adb,'preview'));preview.post('/api/login',headers=HEADER,json={'username':'student','password':PASSWORD});u=preview.get('/api/me').json();preview.put('/api/progress/lesson-001',headers={**HEADER,'X-CSRF-Token':u['csrf']},json={'completed':True});self.assertEqual(preview.get('/api/dashboard').json()['completed'],1)
        for name in ('rights','pedagogy'):self.decide(name,name)
        self.assertEqual(self.clients['student'].get('/api/dashboard').json()['completed'],0);preview.close()
if __name__=='__main__':unittest.main()
