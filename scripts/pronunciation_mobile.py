"""Focused mobile checks on actual SPA + API; audio decoded from real authenticated WAV bytes.
Android bridge itself and audible output on a physical phone are not tested here.
"""
import base64,json,os,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from fastapi.testclient import TestClient
from englishpro.app import create_app
from playwright.sync_api import sync_playwright,expect

def main():
    out=ROOT/'output/browser';out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as t,TestClient(create_app(app_db=Path(t)/'app.sqlite',mode='preview')) as c,sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--mute-audio']);p=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
        def bridge(src,req):
            r=c.request(req['method'],req['path'],headers=req['headers'],content=req.get('body'));return {'status':r.status_code,'text':r.text}
        p.expose_binding('asgiBridge',bridge);p.set_content('<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"></head><body><div id="app"></div><div id="toast" role="status"></div></body></html>');p.add_style_tag(content=(ROOT/'englishpro/web/assets/app.css').read_text());p.evaluate('''() => {window.fetch=async (path,opts={})=>{const r=await window.asgiBridge({path,method:opts.method||'GET',headers:opts.headers||{},body:opts.body||null});return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>JSON.parse(r.text)}}}''');p.add_script_tag(content=(ROOT/'englishpro/web/assets/app.js').read_text())
        p.get_by_role('button',name='New here? Create account').click();assert p.evaluate('englishProBack()');expect(p.get_by_role('heading',name='Welcome back')).to_be_visible()
        p.get_by_role('button',name='New here? Create account').click();p.get_by_label('Username').fill('soundreader');p.get_by_label('Display name').fill('Sound Reader');p.get_by_label('Password',exact=True).fill('long-password-123');p.get_by_role('button',name='Create account',exact=True).click();p.get_by_role('button',name='Nanti saja',exact=True).click();expect(p.get_by_role('heading',name='Good to see you, Sound Reader.')).to_be_visible();assert p.evaluate('englishProBack()') is False
        p.evaluate("S.dictionary.q='beautiful';show('dictionary')");entry=p.locator('.dictionary-entry').filter(has=p.get_by_role('heading',name='beautiful',exact=True));expect(entry.locator('.ipa')).to_be_visible();button=entry.get_by_role('button',name='Dengarkan beautiful',exact=True);url=button.get_attribute('data-audio');r=c.get(url);assert r.status_code==200 and r.content[:4]==b'RIFF'
        # about:blank offline bridge cannot resolve relative media URLs. Supply exact authenticated response bytes to real HTMLAudioElement.
        p.evaluate('''([url,bytes])=>{const NativeAudio=window.Audio;window.Audio=function(src){window.actualRequestedURL=src;const a=new NativeAudio(src===url?'data:audio/wav;base64,'+bytes:src);window.actualAudio=a;return a}}''',[url,base64.b64encode(r.content).decode()]);button.click();p.wait_for_function('window.actualAudio && actualAudio.readyState>=2 && (actualAudio.currentTime>0 || actualAudio.ended)');assert p.evaluate('actualRequestedURL')==url
        entry.evaluate('(e)=>e.scrollIntoView({block:"start"})');p.screenshot(path=str(out/'pronunciation_mobile.png'));entry.screenshot(path=str(out/'pronunciation_full.png'));p.evaluate("S.dictionary.q='bank';show('dictionary')");bank=p.locator('.dictionary-entry').filter(has=p.get_by_role('heading',name='bank',exact=True));expect(bank.locator('.vocab-sense')).to_have_count(2);bank.screenshot(path=str(out/'pronunciation_bank.png'))
        p.evaluate("show('toeicCenter')");p.locator('[data-toeic-start="lr"][data-task="p5"]').click();expect(p.locator('#toeicTimer')).not_to_have_text('--:--');p.locator('#toeicForm input[name=choice][value="0"]').check();sid=p.evaluate('S.toeic.id');p.on('dialog',lambda d:d.accept());assert p.evaluate('englishProBack()');expect(p.get_by_role('heading',name='TOEIC practice center')).to_be_visible();res=c.get('/api/toeic/attempts/'+sid).json();assert res['state']=='active' and len(res['answers'])==1,res;assert not errors,errors
        b.close();print('PASS: auth back / root; real audio decoding & button dispatch; clean mobile previews; active timed Back persists response without finishing; no JS errors')
if __name__=='__main__':main()
