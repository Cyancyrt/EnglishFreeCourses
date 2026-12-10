"""Reference data and actual app route tests with a minimal isolated content DB."""
import sqlite3,tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
from englishpro.app import create_app
from englishpro.core import connect,create_user
from englishpro.reference_data import TABLES
import collect

def fixture(path):
    with sqlite3.connect(path) as db:
        collect.setup(db)
        db.execute('CREATE TABLE draft_items(id TEXT PRIMARY KEY, kind TEXT, skill TEXT, exam_scope TEXT, payload_json TEXT, status TEXT, origin TEXT)')
        db.execute('CREATE TABLE learning_catalog(content_id TEXT,lookup_key TEXT,skill TEXT,cefr TEXT,topic TEXT,exam_scope TEXT,raw_fingerprint TEXT)')
        db.execute('CREATE TABLE starter_words(word TEXT PRIMARY KEY)')

class ReferenceTests(unittest.TestCase):
    def test_data(self):
        by={t['id']:t for t in TABLES}
        self.assertEqual(len(by),19);self.assertEqual(sum(len(t['rows']) for t in TABLES),561)
        for t in TABLES:
            self.assertEqual(len({tuple(r) for r in t['rows']}),len(t['rows']))
            self.assertTrue(all(0<i<len(t['columns']) for i in t['answers']))
            self.assertTrue(all(len(r)==len(t['columns']) and all(r) for r in t['rows']))
        self.assertEqual(len(by['regular']['rows']),100);self.assertEqual(len(by['irregular']['rows']),114)
        self.assertTrue(all(r[1]==r[2] for r in by['regular']['rows']))
        self.assertIn(['go','went','gone','pergi'],by['irregular']['rows'])
        self.assertFalse(set(r[0] for r in by['regular']['rows']) & set(r[0] for r in by['irregular']['rows']))
    def test_auth_and_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);fixture(p/'content.sqlite')
            for mode in ('preview','approved'):
                app=create_app(content_db=p/'content.sqlite',app_db=p/(mode+'.sqlite'),mode=mode)
                with connect(p/(mode+'.sqlite')) as db:create_user(db,'referenceuser','Reference User','reference-pass-123','admin')
                with TestClient(app) as c:
                    self.assertEqual(c.get('/api/reference').status_code,401)
                    self.assertEqual(c.post('/api/login',headers={'X-EnglishPro':'1'},json={'username':'referenceuser','password':'reference-pass-123'}).status_code,200)
                    r=c.get('/api/reference');self.assertEqual(r.status_code,200 if mode=='preview' else 403)
                    if mode=='preview':self.assertEqual(r.json()['total'],561);self.assertEqual(r.json()['review_status'],'draft');self.assertEqual(r.json()['tables'],TABLES)
                    self.assertEqual(c.get('/api/config').json()['version'],'2.4.0')
                    self.assertEqual(c.get('/assets/reference.js').status_code,200)
if __name__=='__main__':unittest.main()
