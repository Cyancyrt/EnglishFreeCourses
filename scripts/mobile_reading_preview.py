"""Actual mobile screenshots using Chromium + FastAPI ASGI test client."""
import tempfile,sys,os,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from fastapi.testclient import TestClient
from englishpro.app import create_app
from playwright.sync_api import sync_playwright,expect

def main():
    out=ROOT/'output/browser';out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as t, TestClient(create_app(app_db=Path(t)/'app.sqlite',mode='preview')) as c, sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
        def bridge(src,req):
            r=c.request(req['method'],req['path'],headers=req['headers'],content=req.get('body'));return {'status':r.status_code,'text':r.text}
        p.expose_binding('asgiBridge',bridge)
        p.set_content('<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"></head><body><div id="app"></div><div id="toast" role="status"></div></body></html>')
        p.add_style_tag(content=(ROOT/'englishpro/web/assets/app.css').read_text());p.evaluate('''() => {window.fetch=async (path,opts={})=>{const r=await window.asgiBridge({path,method:opts.method||'GET',headers:opts.headers||{},body:opts.body||null});return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>JSON.parse(r.text)}}}''');p.add_script_tag(content=(ROOT/'englishpro/web/assets/app.js').read_text())
        p.get_by_role('button',name='New here? Create account').click();p.get_by_label('Username').fill('mobile_reader');p.get_by_label('Display name').fill('Mobile Reader');p.get_by_label('Password',exact=True).fill('long-password-123');p.get_by_role('button',name='Create account',exact=True).click();p.get_by_role('button',name='Nanti saja',exact=True).click();expect(p.get_by_role('heading',name='Good to see you, Mobile Reader.')).to_be_visible()
        p.evaluate("show('detail','lesson-001')");expect(p.locator('.rule-pair')).to_have_count(3);p.evaluate('window.scrollTo(0,0)');p.screenshot(path=str(out/'mobile_lesson_top.png'));p.screenshot(path=str(out/'mobile_lesson_full.png'),full_page=True);p.locator('.lesson-rule').evaluate('(e)=>e.scrollIntoView({block:"start"})');p.screenshot(path=str(out/'mobile_lesson_rule.png'))
        p.evaluate("show('detail','p3-021')");expect(p.locator('.lesson-trap')).to_be_visible();assert p.locator('.mistake-after').count()==0
        p.evaluate("S.vocab.q='analysis';show('vocabulary')");expect(p.get_by_text('analisis; kajian terperinci',exact=True)).to_be_visible();p.locator('.dictionary-entry').first.evaluate('(e)=>e.scrollIntoView({block:"start"})');p.screenshot(path=str(out/'mobile_vocabulary.png'))
        p.evaluate("S.dictionary.q='bank';show('dictionary')");entry=p.locator('.dictionary-entry').filter(has=p.get_by_role('heading',name='bank',exact=True));expect(entry.locator('.vocab-sense')).to_have_count(2);entry.evaluate('(e)=>e.scrollIntoView({block:"start"})');p.screenshot(path=str(out/'mobile_dictionary_bank.png'));entry.screenshot(path=str(out/'mobile_dictionary_bank_full.png'));assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
        b.close();print('Focused mobile preview: passed')
if __name__=='__main__':main()
