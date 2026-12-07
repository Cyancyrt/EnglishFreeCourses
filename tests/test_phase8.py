import asyncio, json, shutil, sqlite3, tempfile, unittest
from pathlib import Path
from fastapi.testclient import TestClient
from englishpro.core import ROOT,connect,migrate,create_user,issue_session
from englishpro.security import BoundedBodyMiddleware
from englishpro.app import create_app
import governance,backup_release,collect,port_data

class ReleaseTests(unittest.TestCase):
    def test_same_reviewer_cli_rejected_and_append_only(self):
        with tempfile.TemporaryDirectory() as t,connect(Path(t)/'content.sqlite') as db:
            collect.setup(db);port_data.rebuild(db)
            governance.decide(db,'draft','lesson-001','rights','approved','Reviewer A','fixture only')
            with self.assertRaises(ValueError):governance.decide(db,'draft','lesson-001','pedagogy','approved',' reviewer a ','fixture only')
            self.assertEqual(db.execute('SELECT count(*) FROM reviewed_drafts').fetchone()[0],0)
            governance.decide(db,'draft','lesson-001','pedagogy','approved','Reviewer B','fixture only')
            self.assertEqual(db.execute('SELECT count(*) FROM reviewed_drafts').fetchone()[0],1)
            for sql in ('UPDATE review_events SET evidence="tamper"','DELETE FROM review_events'):
                with self.assertRaises(sqlite3.IntegrityError):db.execute(sql)
    def test_old_same_reviewer_pair_remains_unapproved(self):
        with tempfile.TemporaryDirectory() as t,connect(Path(t)/'content.sqlite') as db:
            collect.setup(db);port_data.rebuild(db)
            fp=db.execute("SELECT fingerprint FROM review_targets WHERE target_id='lesson-001'").fetchone()[0]
            for dim in ('rights','pedagogy'):db.execute('INSERT INTO review_events(target_type,target_id,fingerprint,dimension,decision,reviewer,evidence,created_at) VALUES(?,?,?,?,?,?,?,?)',('draft','lesson-001',fp,dim,'approved','same','fixture','2026'))
            self.assertEqual(db.execute('SELECT count(*) FROM reviewed_drafts').fetchone()[0],0)
    def test_actual_asgi_body_limit(self):
        async def run():
            sent=[];msgs=iter([{'type':'http.request','body':b'x'*20,'more_body':True},{'type':'http.request','body':b'x'*20,'more_body':False}])
            async def recv():return next(msgs)
            async def send(m):sent.append(m)
            async def app(*a):self.fail('Oversized body reached app')
            await BoundedBodyMiddleware(app,32)({'type':'http','method':'POST','headers':[(b'content-length',b'1')]},recv,send)
            self.assertEqual(sent[0]['status'],413)
        asyncio.run(run())
    def test_body_replay(self):
        async def run():
            msgs=iter([{'type':'http.request','body':b'abc','more_body':True},{'type':'http.request','body':b'def','more_body':False}]);seen=[]
            async def recv():return next(msgs)
            async def app(s,r,send):seen.append(await r())
            await BoundedBodyMiddleware(app,32)({'type':'http','method':'POST'},recv,None)
            self.assertEqual(seen,[{'type':'http.request','body':b'abcdef','more_body':False}])
        asyncio.run(run())
    def test_release_headers_and_private_paths(self):
        with tempfile.TemporaryDirectory() as t:
            cdb=Path(t)/'content.sqlite';shutil.copy2(ROOT/'output/content.sqlite',cdb)
            with TestClient(create_app(cdb,Path(t)/'app.sqlite','preview')) as c:
                r=c.get('/api/config');self.assertEqual(r.json()['version'],'1.5.3');self.assertEqual(r.headers['cache-control'],'no-store');self.assertIn('camera=()',r.headers['permissions-policy'])
                for p in ('/backup_manifest.json','/runtime/app.sqlite','/output/content.sqlite','/data/phase7_items.json'):
                    self.assertEqual(c.get(p).status_code,404)
                u=c.post('/api/register',headers={'X-EnglishPro':'1'},json={'username':'student','display_name':'Student','password':'testing-password-123'}).json()
                r=c.patch('/api/me',headers={'X-EnglishPro':'1','X-CSRF-Token':b'\xff'},json={'display_name':'Test','track':'TOEFL'});self.assertEqual(r.status_code,403)
                r=c.post('/api/logout',headers={'X-EnglishPro':'1','X-CSRF-Token':u['csrf']});self.assertIn('HttpOnly',r.headers['set-cookie']);self.assertEqual(c.get('/api/me').status_code,401)
    def test_backup_recovery_and_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            base=Path(t);root=base/'app';(root/'output').mkdir(parents=True);(root/'data/audio').mkdir(parents=True);(root/'licenses').mkdir();(root/'sources.json').write_text('[]');(root/'data/audio/test.wav').write_bytes(b'fixture');(root/'licenses/notice.txt').write_text('fixture')
            migrate(root/'runtime/app.sqlite')
            with connect(root/'runtime/app.sqlite') as db:
                uid=create_user(db,'student','Student','testing-password-123');issue_session(db,uid)
            with connect(root/'output/content.sqlite') as db:db.execute('CREATE TABLE fixture(id INTEGER PRIMARY KEY)');db.execute('INSERT INTO fixture VALUES(1)')
            dest=base/'backup';self.assertEqual(backup_release.make_backup(root,dest),5);self.assertEqual(len(backup_release.verify_backup(dest)['files']),5)
            recovery=base/'recovery';backup_release.recover(dest,recovery)
            with connect(recovery/'runtime/app.sqlite') as db:self.assertEqual(db.execute('SELECT count(*) FROM users').fetchone()[0],1);self.assertEqual(db.execute('SELECT count(*) FROM sessions').fetchone()[0],0)
            with connect(recovery/'output/content.sqlite') as db:self.assertEqual(db.execute('SELECT * FROM fixture').fetchone()[0],1)
            with self.assertRaises(ValueError):backup_release.recover(dest,recovery)
            (dest/'data/audio/test.wav').write_bytes(b'tampered');with_bad=base/'invalid'
            with self.assertRaises(ValueError):backup_release.recover(dest,with_bad)
            self.assertFalse(with_bad.exists())
    def test_backup_manifest_paths(self):
        for x in ('../runtime/app.sqlite','data/../sources.json','C:/file','data\\file','/etc/passwd','runtime/other.sqlite'):
            with self.assertRaises(ValueError):backup_release.safe_relative(x)

class CorrectionTests(unittest.TestCase):
    def test_corrections_preserve_keys_and_are_idempotent(self):
        from englishpro.release_content import IDS,apply
        with tempfile.TemporaryDirectory() as t:
            cdb=Path(t)/'content.sqlite';shutil.copy2(ROOT/'output/content.sqlite',cdb)
            with connect(cdb) as db:
                for ident in IDS:
                    p=json.loads(db.execute('SELECT payload_json FROM draft_items WHERE id=?',(ident,)).fetchone()[0]);self.assertEqual(p['options'][p['key']],'cooperation');self.assertNotIn('cooperating',p['options'])
                self.assertEqual(apply(db),[])
    def test_corrections_skip_user_edits(self):
        from englishpro.release_content import IDS,apply
        from englishpro.mock_seed import install
        from englishpro.learning import install_seed
        from englishpro.toefl_seed import install as tf
        from englishpro.ielts_seed import install as ie
        from englishpro.toeic_seed import install as tc
        with tempfile.TemporaryDirectory() as t,connect(Path(t)/'content.sqlite') as db:
            collect.setup(db);port_data.rebuild(db);install_seed(db);tf(db);ie(db);tc(db);install(db)
            db.execute('UPDATE draft_items SET origin=? WHERE id=?',('custom author revision',IDS[0]));self.assertEqual(apply(db),[]);self.assertEqual(db.execute('SELECT origin FROM draft_items WHERE id=?',(IDS[0],)).fetchone()[0],'custom author revision')

if __name__=='__main__':unittest.main()
