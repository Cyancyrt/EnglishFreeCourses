import json,tempfile,unittest,datetime,sys
from pathlib import Path
from fastapi.testclient import TestClient
from englishpro.app import create_app
from englishpro.core import ROOT,connect
from englishpro.exam_forms import ITEMS,PASSAGES,ROUTING
from englishpro.exam_readiness import raw_reference,rounded_band,points,model_prediction
from scripts.calibrate_exam import calibrate
H={'X-EnglishPro':'1'}
class ExamReadiness(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.adb=Path(self.tmp.name)/'app.sqlite';self.c=TestClient(create_app(app_db=self.adb,mode='preview'));self.addCleanup(self.c.close)
        self.assertEqual(self.c.post('/api/register',headers=H,json={'username':'readiness','display_name':'Learner','password':'test-password-123'}).status_code,201)
        self.h={**H,'X-CSRF-Token':self.c.get('/api/me').json()['csrf']}
    def req(self,method,path,data=None,status=200):
        r=self.c.request(method,'/api/'+path,headers=self.h,json=data);self.assertEqual(r.status_code,status,r.text);return r.json()
    def test_reading_form_all_40_and_repeat(self):
        p=self.req('GET','mock/profiles');self.assertEqual(len(p['profiles']),9);self.assertEqual(p['supplemental'][0]['sections'][0]['items'],40)
        self.assertTrue(all(len(t.split())>=500 for _,t in PASSAGES))
        for run in range(2):
            a=self.req('POST','mock/attempts',{'exam':'ielts','profile':'academic-reading-b'},201);url='mock/attempts/'+a['id'];self.assertEqual(len(a['items']),40);self.assertEqual(a['deadline']-a['server_now'],3600)
            self.assertEqual(len({x['stimulus']['id'] for x in a['items']}),3)
            for i in a['items']:
                self.assertNotIn('key',i['payload']);self.assertNotIn('explanation',i['payload']);p=ITEMS[i['id']][1];v=p['key'][0] if p['exercise_type']=='short_answer' else p['key'];self.req('PUT',url+'/response',{'item_id':i['id'],'response':v})
            self.req('GET',url+'?review=0',status=409);r=self.req('POST',url+'/finish-section');self.assertEqual(r['summary']['correct'],40);self.assertEqual(r['summary']['sections'][0]['diagnostic_points'],40);self.assertEqual(r['summary']['sections'][0]['diagnostic_max'],40);self.assertFalse(r['official_score']);self.assertEqual(len(r['summary']['sections'][0]['tasks']),3)
            lab=self.req('GET','exam-readiness');self.assertEqual(lab['mocks'][0]['repeated'],bool(run));self.assertEqual(lab['mocks'][0]['estimates'],[])
    def test_benchmark_validation_and_ownership(self):
        self.req('GET','exam-readiness');today=datetime.date.today().isoformat();d={'exam':'ielts','source':'official_exam','date':today,'scores':{'reading':8,'listening':7.5,'writing':7,'speaking':7.5}}
        x=self.req('POST','exam-readiness/benchmark',d,201);res=self.req('GET','exam-readiness')['benchmarks'][0];self.assertEqual(res['overall'],7.5);self.assertTrue(res['meets_study_target']);self.req('POST','exam-readiness/benchmark',{**d,'scores':{'reading':7.2}},400);self.req('POST','exam-readiness/benchmark',{**d,'exam':'toefl'},400);self.req('POST','exam-readiness/benchmark',{**d,'attempt_id':'unowned'},400)
        other=TestClient(self.c.app);self.addCleanup(other.close);other.post('/api/register',headers=H,json={'username':'readiness2','display_name':'Other','password':'test-password-123'});h={**H,'X-CSRF-Token':other.get('/api/me').json()['csrf']};self.assertEqual(other.get('/api/exam-readiness').json()['benchmarks'],[]);self.assertEqual(other.delete('/api/exam-readiness/benchmark/'+str(x['id']),headers=h).status_code,404);self.req('DELETE','exam-readiness/benchmark/'+str(x['id']));self.assertEqual(self.req('GET','exam-readiness')['benchmarks'],[])
    def test_reference_and_points(self):
        self.assertEqual(raw_reference('reading',30),'around 7.0');self.assertEqual(rounded_band(7.25),7.5);self.assertEqual(rounded_band(5.125),5.0);self.req('GET','exam-readiness/ielts-reference?skill=reading&raw=41',status=400);self.assertEqual(points({'exercise_type':'matching','key':[0,1,2]},[0,2,2]),(2,3));self.assertEqual(points({'exercise_type':'multi_select','key':[0,1]},[0,2]),(1,2));self.assertEqual(points({'exercise_type':'speaking'},'notes'),(0,0))
    def test_approved_gate(self):
        with TestClient(create_app(app_db=self.adb,mode='approved')) as c:
            self.assertEqual(c.post('/api/login',headers=H,json={'username':'readiness','password':'test-password-123'}).status_code,200);h={**H,'X-CSRF-Token':c.get('/api/me').json()['csrf']};self.assertEqual(c.get('/api/mock/profiles').json()['supplemental'],[]);self.assertEqual(c.post('/api/mock/attempts',headers=h,json={'exam':'ielts','profile':'academic-reading-b'}).status_code,400)
    def test_routing_pilot_both_paths(self):
        for correct,route in [(False,'foundation'),(True,'advanced')]:
            a=self.req('POST','mock/attempts',{'exam':'toefl','profile':'ibt-reading-routing'},201);url='mock/attempts/'+a['id'];self.assertEqual(len(a['items']),6)
            if correct:
                for i in a['items']:
                    p=ROUTING[i['id']][1];v=p['key'][0] if p['exercise_type']=='short_answer' else p['key'];self.req('PUT',url+'/response',{'item_id':i['id'],'response':v})
            a=self.req('POST',url+'/finish-section');self.assertEqual(a['state'],'between');self.assertIsNone(a['feedback']);self.assertEqual(a['items'],[])
            a=self.req('POST',url+'/next');self.assertTrue(all(route in i['id'] for i in a['items']));self.assertEqual(len(a['items']),6);r=self.req('POST',url+'/finish-section');self.assertEqual(r['summary']['objective_total'],12);self.assertFalse(r['official_score']);self.assertEqual(self.req('GET','exam-readiness')['mocks'][0]['estimates'],[])
    def test_compact_payload_and_rehydration(self):
        a=self.req('POST','mock/attempts',{'exam':'ielts','profile':'academic-reading-b'},201);url='mock/attempts/'+a['id'];regular=self.c.get('/api/'+url);compact=self.c.get('/api/'+url+'?compact=true');d=compact.json();self.assertEqual(len(d['stimuli']),3)
        self.assertLess(len(compact.content),len(regular.content)*.5)
        for i in d['items']:i['stimulus']=d['stimuli'][i.pop('stimulus_ref')]
        self.assertEqual(d['items'],regular.json()['items']);print('MOCK_API_BYTES',len(regular.content),len(compact.content))
    def test_calibration_synthetic_fixture_only(self):
        # Mathematical fixture; never a real model or exported production data.
        rows=[]
        for split,n in [('train',60),('calibration',30),('test',30)]:
            for i in range(n):
                raw=[10,15,20,25,30,35][i%6];rows.append(dict(participant_id=f'{split}-{i}',split=split,exam='ielts',profile='academic-reading-b',form_hash='a'*64,mode='preview',section='reading',raw=str(raw),maximum='40',official_band=str(2+raw/10),days_between='10',verified='yes',first_attempt='yes'))
        m=calibrate(rows);self.assertEqual(m['status'],'eligible_for_review');self.assertEqual(m['metrics']['mae'],0);p=model_prediction(m,'ielts','academic-reading-b','a'*64,'reading',30,40,'preview');self.assertEqual(p['estimate'],5.0);self.assertIsNone(model_prediction(m,'ielts','academic-reading-b','b'*64,'reading',30,40,'preview'));self.assertIsNone(model_prediction(m,'ielts','academic-reading-b','a'*64,'reading',39,40,'preview'));self.assertRaises(ValueError,calibrate,rows[:30]);self.assertRaises(ValueError,calibrate,rows+[rows[0]])
if __name__=='__main__':unittest.main()
