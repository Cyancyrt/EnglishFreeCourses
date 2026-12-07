"""Placement endpoint, evidence bounds, isolation, and migration tests."""
import tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
from englishpro.app import create_app
from englishpro.core import connect,migrate,ROOT
from englishpro.placement import bank,estimate

class PlacementTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.db=Path(self.tmp.name)/'app.sqlite'
        self.app=create_app(app_db=self.db,mode='preview');self.c=TestClient(self.app);self.addCleanup(self.c.close)
        self.h=self.register(self.c,'screening')
    def register(self,c,name):
        r=c.post('/api/register',headers={'X-EnglishPro':'1'},json={'username':name,'display_name':name,'password':'screening-password-123'});self.assertEqual(r.status_code,201,r.text);return {'X-EnglishPro':'1','X-CSRF-Token':r.json()['csrf']}
    def post(self,path,data={},status=200):
        r=self.c.post('/api/placement/'+path,headers=self.h,json=data);self.assertEqual(r.status_code,status,r.text);return r.json()
    def test_bank_and_scoring(self):
        items=bank();self.assertEqual(len(items),24);self.assertEqual(len({q['id'] for q in items}),24)
        self.assertTrue(all(x['level']=='extension' for x in estimate(items,{q['id']:q['key'] for q in items})))
        self.assertTrue(all(x['level']=='foundation' for x in estimate(items,{q['id']:(q['key']+1)%4 for q in items})))
        self.assertTrue(all(x['level'] is None for x in estimate(items,{})))
        for s in estimate(items,{q['id']:q['key'] for q in items if q['tier']!='extension'}):self.assertEqual(s['level'],'development')
    def test_resume_and_private_keys(self):
        d=self.post('start');self.assertEqual(d['total'],24);self.assertTrue(all('key' not in q and 'explanation' not in q and 'lesson' not in q for q in d['items']))
        self.post('answer',{'item_id':'pl-01','choice':1});self.post('answer',{'item_id':'pl-01','choice':0});self.assertEqual(self.post('start')['answers'],{'pl-01':0})
        self.post('answer',{'item_id':'bad','choice':1},404);self.post('answer',{'item_id':'pl-01','choice':True},422);self.post('answer',{'item_id':'pl-01','choice':4},422)
        d=self.post('finish');self.assertEqual(d['state'],'finished');self.assertEqual(d['items'][0]['key'],1);self.assertTrue(all(x['level'] is None for x in d['skills']));self.post('answer',{'item_id':'pl-01','choice':1},409);self.assertEqual(self.post('finish'),d)
    def test_path_and_completion(self):
        self.assertEqual(self.c.get('/api/placement/path').json()['state'],'screening_required');self.post('start')
        for q in bank():self.post('answer',{'item_id':q['id'],'choice':(q['key']+1)%4 if q['skill']=='grammar' else q['key']})
        self.post('finish');d=self.c.get('/api/placement/path').json();self.assertEqual(d['groups'][0]['skill'],'grammar');self.assertEqual(d['groups'][0]['level'],'foundation');self.assertEqual(len(d['groups']),6);self.assertIsNone(d['groups'][-1]['level']);self.assertTrue(any('Konsep' in x['reason'] for x in d['groups'][0]['items']))
        for g in d['groups']:
            for i in g['items']:self.assertEqual(self.c.get('/api/catalog/'+i['id']).status_code,200)
        item=d['groups'][0]['items'][0];r=self.c.put('/api/progress/'+item['id'],headers=self.h,json={'completed':True});self.assertEqual(r.status_code,200,r.text)
        d2=self.c.get('/api/placement/path').json();self.assertNotEqual(d2['groups'][0]['items'][0]['id'],item['id'])
    def test_isolation_and_csrf(self):
        self.post('start');self.post('answer',{'item_id':'pl-01','choice':1});other=TestClient(self.app);self.addCleanup(other.close);self.register(other,'other_screening');self.assertEqual(other.get('/api/placement').json()['state'],'new');self.assertEqual(other.post('/api/placement/start',headers={'X-EnglishPro':'1'},json={}).status_code,403);self.assertEqual(TestClient(self.app).get('/api/placement').status_code,401)
    def test_v7_migration(self):
        with connect(self.db) as db:db.execute('DROP TABLE placement_attempts');db.execute('PRAGMA user_version=7')
        migrate(self.db);migrate(self.db)
        with connect(self.db) as db:self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],8);self.assertEqual(db.execute('SELECT count(*) FROM users').fetchone()[0],1);self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])
    def test_approved_mode_does_not_expose_screening(self):
        app=create_app(app_db=self.db,mode='approved');c=TestClient(app);self.addCleanup(c.close);r=c.post('/api/login',headers={'X-EnglishPro':'1'},json={'username':'screening','password':'screening-password-123'});self.assertEqual(r.status_code,200);h={'X-EnglishPro':'1','X-CSRF-Token':r.json()['csrf']};self.assertEqual(c.get('/api/placement').json()['state'],'unavailable');self.assertEqual(c.post('/api/placement/start',headers=h,json={}).status_code,403)
