"""Exercise the reader layout against actual ASGI responses and capture fresh viewports."""
import tempfile,sys,os,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from fastapi.testclient import TestClient
from englishpro.app import create_app
from playwright.sync_api import sync_playwright,expect

def main():
    out=ROOT/'output/browser';out.mkdir(exist_ok=True);checks=[];errors=[]
    with tempfile.TemporaryDirectory() as t, sync_playwright() as pw:
        cdb=Path(t)/'content.sqlite';shutil.copy2(ROOT/'output/content.sqlite',cdb)
        with TestClient(create_app(content_db=cdb,app_db=Path(t)/'app.sqlite',mode='preview')) as c:
            b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox']);p=b.new_page(viewport={'width':1440,'height':1000});p.on('pageerror',lambda e:errors.append(str(e)))
            def bridge(src,req):
                r=c.request(req['method'],req['path'],headers=req['headers'],content=req.get('body'));return {'status':r.status_code,'text':r.text}
            p.expose_binding('asgiBridge',bridge)
            p.set_content('<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"></head><body><div id="app"></div><div id="toast" role="status"></div></body></html>')
            p.add_style_tag(content=(ROOT/'englishpro/web/assets/app.css').read_text());p.evaluate('''() => {window.fetch=async (path,opts={})=>{const r=await window.asgiBridge({path,method:opts.method||'GET',headers:opts.headers||{},body:opts.body||null});return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>JSON.parse(r.text)}}}''');p.add_script_tag(content=(ROOT/'englishpro/web/assets/app.js').read_text())
            p.get_by_role('button',name='New here? Create account').click();p.get_by_label('Username').fill('reader_test');p.get_by_label('Display name').fill('Alex Morgan');p.get_by_label('Password',exact=True).fill('long-password-123');p.get_by_role('button',name='Create account',exact=True).click();p.get_by_role('button',name='Nanti saja',exact=True).click();expect(p.get_by_role('heading',name='Good to see you, Alex Morgan.')).to_be_visible()
            p.evaluate("show('detail','lesson-001')");expect(p.locator('.rule-pair')).to_have_count(3);expect(p.get_by_role('navigation',name='Daftar isi materi')).to_be_visible();p.evaluate('window.scrollTo(0,0)');p.screenshot(path=str(out/'web_reader_lesson.png'));checks.append('Desktop lesson has real examples and outline')
            p.get_by_role('button',name='03 Inti materi').click();expect(p.locator('#lesson-rules h2')).to_be_focused();assert p.locator('#lesson-rules').evaluate('(e)=>Math.abs(e.getBoundingClientRect().top)<60');p.screenshot(path=str(out/'web_reader_rules.png'));checks.append('Outline jump navigates and focuses target without changing route')
            p.get_by_role('button',name='05 Quick check').click();p.locator('.lesson-check input').fill('is');p.get_by_text('Perlihatkan pembahasan',exact=True).click();expect(p.get_by_text('is — price adalah subjek tunggal.')).to_be_visible();p.get_by_role('button',name='02 Contoh & alasan').click();expect(p.locator('.lesson-check input')).to_have_value('is');checks.append('Outline preserves quick-check draft and discussion')
            for width in (320,360,390,430,768,1024,1250,1440,1920):
                p.set_viewport_size({'width':width,'height':844});p.evaluate('window.scrollTo(0,0)');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),width;assert p.locator('.lesson-example').first.evaluate('(e)=>e.scrollWidth<=e.clientWidth'),width;assert p.locator('.rule-layout').evaluate('(e)=>e.scrollWidth<=e.clientWidth'),width
                if width==390:p.screenshot(path=str(out/'web_reader_mobile.png'));p.locator('#lesson-rules').evaluate('(e)=>e.scrollIntoView({block:"start"})');p.screenshot(path=str(out/'web_reader_mobile_rules.png'))
            checks.append('No horizontal overflow at 9 widths from 320 to 1920px')
            for ident in ('p3-021','p5-075','p6-095'):
                p.evaluate('(id)=>show("detail",id)',ident);expect(p.locator('.lesson-guide')).to_be_visible();expect(p.locator('.lesson-example')).to_have_count(3);assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                if ident=='p3-021':assert p.locator('.mistake-after').count()==0
            checks.append('Reading, IELTS writing and TOEIC writing guides retain content')
            p.set_viewport_size({'width':1440,'height':1000});p.evaluate("S.vocab.q='analysis';show('vocabulary')");expect(p.get_by_text('analisis; kajian terperinci',exact=True)).to_be_visible();p.evaluate('window.scrollTo(0,0)');p.screenshot(path=str(out/'web_reader_vocab.png'));expect(p.locator('.dictionary-entry').first.locator('.ipa')).to_be_visible();assert not p.locator('.dictionary-entry').first.get_by_text('ARPAbet (data teknis)',exact=True).is_visible();checks.append('Desktop vocabulary retains IPA, meanings and hidden metadata')
            p.evaluate("S.dictionary.q='bank';show('dictionary')");entry=p.locator('.dictionary-entry').filter(has=p.get_by_role('heading',name='bank',exact=True));expect(entry.locator('.vocab-sense')).to_have_count(2);entry.evaluate('(e)=>e.scrollIntoView({block:"start"})');p.screenshot(path=str(out/'web_reader_dictionary.png'));checks.append('Dictionary multiple meanings unchanged')
            assert not errors,errors;b.close()
    (out/'web_reader_results.json').write_text(json.dumps({'checks':checks,'errors':errors},indent=2));print('\n'.join(checks));print(f'{len(checks)} checks passed')
if __name__=='__main__':main()
