"""Persistent flags, result privacy and additive schema migration."""
import tempfile, unittest, shutil, json, time
from pathlib import Path
from fastapi.testclient import TestClient
from englishpro.app import create_app
from englishpro.core import ROOT, connect, migrate

class ExamReview(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        p=Path(self.tmp.name);self.db=p/'app.sqlite';self.content=p/'content.sqlite';shutil.copy2(ROOT/'output/content.sqlite',self.content)
        self.c=TestClient(create_app(self.content,self.db,'preview'));self.addCleanup(self.c.close)
        self.assertEqual(self.c.post('/api/register',headers={'X-EnglishPro':'1'},json={'username':'reviewtest','display_name':'Review','password':'test-password-1234'}).status_code,201)
        self.h={'X-EnglishPro':'1','X-CSRF-Token':self.c.get('/api/me').json()['csrf']}
    def req(self,method,path,data=None,status=200):
        r=self.c.request(method,'/api/'+path,headers=self.h,json=data);self.assertEqual(r.status_code,status,r.text);return r.json()
    def test_flags_all_section_engines(self):
        for exam,profile,section in [('toefl','itp-l1','structure'),('ielts','academic','writing'),('toeic','writing','writing')]:
            with self.subTest(exam=exam):
                d=self.req('POST',exam+'/attempts',{'profile':profile,'section':section},201);url=exam+'/attempts/'+d['id'];id=d['items'][0]['id'];self.assertEqual(d['flags'],[])
                self.req('PUT',url+'/flag',{'item_id':id,'flagged':'true'},422)
                self.req('PUT',url+'/flag',{'item_id':'bad','flagged':True},400)
                self.assertEqual(self.req('PUT',url+'/flag',{'item_id':id,'flagged':True})['flags'],[id]);r=self.req('GET',url);self.assertEqual(r['flags'],[id]);self.assertEqual(r['answers'],{});self.assertIsNone(r['feedback'])
                self.assertEqual(self.req('PUT',url+'/flag',{'item_id':id,'flagged':False})['flags'],[])
                self.req('PUT',url+'/flag',{'item_id':id,'flagged':True});d=self.req('POST',url+'/finish');self.assertEqual(d['flags'],[id]);self.assertTrue(d['feedback'][id]['unanswered']);self.req('PUT',url+'/flag',{'item_id':id,'flagged':False},409)
    def test_mock_flags_and_privacy(self):
        d=self.req('POST','mock/attempts',{'exam':'toeic','profile':'lr'},201);url='mock/attempts/'+d['id'];id=d['items'][0]['id'];self.req('PUT',url+'/flag',{'item_id':id,'flagged':True});d=self.req('GET',url);self.assertEqual(d['flags'],[id]);self.assertIsNone(d['feedback']);self.req('POST',url+'/finish-section');self.req('PUT',url+'/flag',{'item_id':id,'flagged':False},409);d=self.req('POST',url+'/next');self.assertEqual(d['flags'],[]);self.req('PUT',url+'/flag',{'item_id':id,'flagged':True},400);self.req('POST',url+'/finish-section');d=self.req('GET',url+'?review=0');self.assertEqual(d['flags'],[id]);self.assertTrue(d['feedback'][id]['unanswered'])
    def test_essay_flag_does_not_change_answer(self):
        d=self.req('POST','ielts/attempts',{'profile':'academic','section':'writing'},201);url='ielts/attempts/'+d['id'];id=d['items'][0]['id'];text='This is a complete draft.'
        self.req('PUT',url+'/response',{'item_id':id,'response':text});self.req('PUT',url+'/flag',{'item_id':id,'flagged':True});d=self.req('GET',url);self.assertEqual(d['answers'][id],text);d=self.req('POST',url+'/finish');self.assertIsNone(d['feedback'][id]['correct']);self.assertFalse(d['feedback'][id].get('unanswered',False))
    def test_expired_and_ownership(self):
        d=self.req('POST','toefl/attempts',{'profile':'itp-l1','section':'structure'},201);url='toefl/attempts/'+d['id'];id=d['items'][0]['id'];other=TestClient(self.c.app);self.addCleanup(other.close);other.post('/api/register',headers={'X-EnglishPro':'1'},json={'username':'otherreview','display_name':'Other','password':'test-password-1234'});h={'X-EnglishPro':'1','X-CSRF-Token':other.get('/api/me').json()['csrf']};self.assertEqual(other.put('/api/'+url+'/flag',headers=h,json={'item_id':id,'flagged':True}).status_code,404)
        with connect(self.db) as c:c.execute('UPDATE toefl_attempts SET deadline=? WHERE id=?',(int(time.time())-1,d['id']))
        self.req('PUT',url+'/flag',{'item_id':id,'flagged':True},409)
    def test_v6_upgrade(self):
        d=self.req('POST','toefl/attempts',{'profile':'itp-l1','section':'structure'},201);url='toefl/attempts/'+d['id'];id=d['items'][0]['id'];self.req('PUT',url+'/response',{'item_id':id,'response':0})
        with connect(self.db) as c:
            for table in ('toefl_attempts','ielts_attempts','toeic_attempts','mock_attempts'):c.execute(f'ALTER TABLE {table} DROP COLUMN flags')
            c.execute('PRAGMA user_version=6')
        migrate(self.db);migrate(self.db);d=self.req('GET',url);self.assertEqual(d['answers'][id],0);self.assertEqual(d['flags'],[])
