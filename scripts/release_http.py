"""Real HTTP smoke test with isolated content/account databases (not a browser)."""
import json, pathlib, tempfile, threading, time, socket, sys, shutil
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import uvicorn,httpx
from englishpro.app import create_app

def main():
    report={'checks':[],'error':None,'transport':'HTTP via Uvicorn / httpx'};server=None;t=None
    try:
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp);shutil.copy2(ROOT/'output/content.sqlite',p/'content.sqlite')
            app=create_app(p/'content.sqlite',p/'app.sqlite','preview')
            sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
            server=uvicorn.Server(uvicorn.Config(app,log_level='warning',proxy_headers=False));t=threading.Thread(target=server.run,kwargs={'sockets':[sock]},daemon=True);t.start()
            try:
                for _ in range(100):
                    if server.started:break
                    time.sleep(.05)
                assert server.started
                with httpx.Client(base_url=f'http://127.0.0.1:{port}',trust_env=False,timeout=5) as c:
                    r=c.get('/');assert r.status_code==200 and 'EnglishPro' in r.text;report['checks'].append('HTML served over real loopback HTTP')
                    assert c.get('/assets/app.js').status_code==200;assert c.get('/api/health').json()['status']=='ok';report['checks'].append('Static assets and health')
                    h={'X-EnglishPro':'1'};r=c.post('/api/register',headers=h,json={'username':'httpfixture','display_name':'HTTP Fixture','password':'http-fixture-password'});assert r.status_code==201,r.text;h['X-CSRF-Token']=r.json()['csrf'];assert c.get('/api/me').status_code==200;report['checks'].append('Registration and session cookie')
                    q=c.get('/api/catalog/question-001').json();r=c.post('/api/practice/question-001/answer',headers=h,json={'choice':1,'revision':q['revision']});assert r.json()['correct'];report['checks'].append('Server-side answer grading')
                    r=c.get('/api/media/transcript-001',headers={'Range':'bytes=0-11'});assert r.status_code==206 and r.content[:4]==b'RIFF';report['checks'].append('Authenticated WAV byte-range response')
                    assert c.get('/output/content.sqlite').status_code==404;assert c.post('/api/logout',headers=h).status_code==200;assert c.get('/api/me').status_code==401;report['checks'].append('Private paths and logout')
            finally:server.should_exit=True;t.join(10);sock.close()
    except Exception as e:report['error']=repr(e)
    report['passed']=len(report['checks']);(ROOT/'output/phase8_http.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));return int(report['error'] is not None)
if __name__=='__main__':raise SystemExit(main())
