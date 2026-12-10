"""Actual Chromium rendering against the preview app, with ASGI bridge."""
import json,os,sys,tempfile,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright,expect
from englishpro.app import create_app

def main():
    out=ROOT/'output/browser';out.mkdir(exist_ok=True,parents=True);checks=[];errors=[]
    with tempfile.TemporaryDirectory() as tmp,TestClient(create_app(app_db=Path(tmp)/'app.sqlite',mode='preview')) as client,sync_playwright() as pw:
        def bridge(src,req):
            r=client.request(req['method'],req['path'],headers=req['headers'],content=req.get('body'));return {'status':r.status_code,'text':r.text}
        browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':1440,'height':1000});page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:(errors.append('native dialog'),d.dismiss()));page.expose_binding('asgiBridge',bridge)
        page.set_content('<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"></head><body><div id="app"></div><div id="toast" role="status"></div></body></html>')
        page.add_style_tag(content=(ROOT/'englishpro/web/assets/app.css').read_text());page.evaluate('''() => {window.fetch=async (path,opts={})=>{const r=await window.asgiBridge({path,method:opts.method||'GET',headers:opts.headers||{},body:opts.body||null});return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>JSON.parse(r.text)}}}''');page.add_script_tag(content=(ROOT/'englishpro/web/assets/app.js').read_text())
        page.get_by_role('button',name='New here? Create account').click();page.get_by_label('Username').fill('examtester');page.get_by_label('Display name').fill('Alex Morgan');page.get_by_label('Password',exact=True).fill('exam-password-123');page.get_by_role('button',name='Create account',exact=True).click();page.get_by_role('button',name='Nanti saja',exact=True).click();page.get_by_role('button',name='Exam score lab',exact=True).click();expect(page.get_by_role('heading',name='Exam score lab')).to_be_visible();expect(page.get_by_text('Belum terkalibrasi',exact=True)).to_be_visible();checks.append('Lab with no uncalibrated score')
        page.locator('#labReference input').fill('30');page.get_by_role('button',name='Lihat referensi').click();expect(page.locator('#labReferenceResult')).to_contain_text('around 7.0');checks.append('Official reference anchor calculator')
        page.locator('#labBenchmark input[name=date]').fill(datetime.date.today().isoformat());
        for skill,score in [('reading','8'),('listening','7.5'),('writing','7'),('speaking','7.5')]:page.locator(f'#labBenchmark input[name={skill}]').fill(score)
        page.get_by_role('button',name='Simpan benchmark').click();expect(page.get_by_text('Target belajar tercapai pada catatan ini',exact=False)).to_be_visible();checks.append('Self-reported benchmark and overall calculation')
        page.locator('#labExam').select_option('toefl');expect(page.locator('#labBenchmark input[name=reading]')).to_have_attribute('max','6');checks.append('TOEFL 1–6 scale and no carried IELTS values')
        page.get_by_role('button',name='Buka simulasi ujian').click();expect(page.get_by_role('heading',name='Mock examinations',exact=True)).to_be_visible();page.locator('[data-mock-start="academic-reading-b"]').click();expect(page.locator('.exam-passage')).to_be_visible();expect(page.locator('#mockTimer')).not_to_have_text('--:--');expect(page.get_by_text('Question 1 of 40',exact=True)).to_be_visible();checks.append('New 40-item timed form begins')
        assert page.evaluate("getComputedStyle(document.querySelector('.exam-reader')).gridTemplateColumns.split(' ').length===2")
        page.locator('.exam-passage').evaluate('(el)=>el.scrollTop=180');page.wait_for_timeout(150);page.locator('#mockForm input[name=choice][value="0"]').check();page.get_by_role('button',name='Next',exact=True).click();expect(page.get_by_text('Question 2 of 40',exact=True)).to_be_visible();assert page.locator('.exam-passage').evaluate('(el)=>el.scrollTop')>0;expect(page.get_by_text('1/40 answered',exact=True)).to_be_visible();checks.append('Save/next and preserved passage position')
        page.locator('.exam-passage').evaluate('(el)=>el.scrollTop=0');expect(page.locator('#toast')).not_to_have_class('show',timeout=6000);page.screenshot(path=str(out/'exam_reader_desktop.png'))
        for width in (320,390,768,1024,1440):
            page.set_viewport_size({'width':width,'height':844});page.wait_for_timeout(120);assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
        checks.append('Exam reader fits five widths')
        page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(200);page.locator('.exam-reader').scroll_into_view_if_needed();page.screenshot(path=str(out/'exam_reader_mobile.png'))
        page.get_by_role('button',name='Finish section',exact=True).click();page.locator('[data-ep-confirm]').click();expect(page.get_by_role('heading',name='Overall practice results')).to_be_visible();expect(page.get_by_text('1/40 diagnostic marks',exact=False)).to_be_visible();checks.append('Custom finish dialog and diagnostic marks')
        page.get_by_role('button',name='Review section',exact=True).click();expect(page.locator('.review-expected-answer')).to_be_visible();expect(page.get_by_role('button',name='Buka materi terkait')).to_be_visible();checks.append('Post-exam answers, rationale and related lesson')
        page.locator('#workspace [data-page=examReadiness]').click();expect(page.get_by_text('Form pertama (riwayat mock lokal)')).to_be_visible();page.set_viewport_size({'width':1440,'height':1000});page.wait_for_timeout(150);page.screenshot(path=str(out/'exam_lab_desktop.png'));page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(150);assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(out/'exam_lab_mobile.png'));checks.append('Completed mock visible in score lab, mobile layout')
        browser.close();assert not errors,errors
    (out/'exam_readiness_browser.json').write_text(json.dumps({'passed':len(checks),'checks':checks,'errors':errors},indent=2));print('\n'.join(checks))
if __name__=='__main__':main()
