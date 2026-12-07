"""Real ASGI backend, Chromium UI onboarding, persistence and path navigation."""
import json,sys,tempfile,shutil,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from englishpro.app import create_app
from englishpro.placement import bank
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright,expect

def main():
    out=ROOT/'output/browser';out.mkdir(exist_ok=True,parents=True);checks=[];errors=[]
    with tempfile.TemporaryDirectory() as tmp:
        c=TestClient(create_app(app_db=Path(tmp)/'app.sqlite',mode='preview'))
        def bridge(src,req):
            r=c.request(req['method'],req['path'],headers=req['headers'],content=req.get('body'));return {'status':r.status_code,'text':r.text}
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
            p=browser.new_page(viewport={'width':390,'height':844});p.on('pageerror',lambda e:errors.append(str(e)));p.on('dialog',lambda d:(errors.append('Native dialog'),d.dismiss()))
            p.expose_binding('asgiBridge',bridge)
            p.set_content('<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"></head><body><div id="app"></div><div id="toast" role="status"></div></body></html>')
            p.add_style_tag(content=(ROOT/'englishpro/web/assets/app.css').read_text());p.evaluate('''() => {window.fetch=async (path,opts={})=>{const r=await window.asgiBridge({path,method:opts.method||'GET',headers:opts.headers||{},body:opts.body||null});return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>JSON.parse(r.text)}}}''');p.add_script_tag(content=(ROOT/'englishpro/web/assets/app.js').read_text())
            p.get_by_role('button',name='New here? Create account').click();p.get_by_label('Username').fill('placementmobile');p.get_by_label('Display name').fill('Alex Morgan');p.get_by_label('Password',exact=True).fill('long-password-123');p.get_by_role('button',name='Create account',exact=True).click();expect(p.get_by_role('heading',name='Kenali kemampuan awalmu')).to_be_visible();p.screenshot(path=str(out/'placement_onboarding.png'));checks.append('Onboarding opens on registration')
            p.get_by_role('button',name='Mulai tes',exact=True).click();expect(p.get_by_role('heading',name=bank()[0]['prompt'])).to_be_visible();p.screenshot(path=str(out/'placement_question.png'));p.locator('#placementform input[value="0"]').check();p.get_by_role('button',name='Next',exact=True).click();expect(p.get_by_role('heading',name=bank()[1]['prompt'])).to_be_visible();assert c.get('/api/placement').json()['answers']=={'pl-01':0};checks.append('Next saves server-side and advances')
            p.get_by_role('button',name='Toggle navigation').click();p.get_by_role('button',name='Sign out').click();p.get_by_label('Username').fill('placementmobile');p.get_by_label('Password',exact=True).fill('long-password-123');p.get_by_role('button',name='Sign in',exact=True).click();expect(p.get_by_role('heading',name=bank()[1]['prompt'])).to_be_visible();checks.append('Login resumes first unanswered question')
            p.get_by_role('button',name='Soal 19',exact=True).click();expect(p.locator('audio')).to_have_attribute('src','/api/media/transcript-001');assert c.get('/api/media/transcript-001').content[:4]==b'RIFF';checks.append('Authenticated listening media')
            p.get_by_role('button',name='Selesaikan tes',exact=True).click();expect(p.get_by_role('alertdialog')).to_be_visible();assert p.evaluate('englishProBack()');expect(p.get_by_role('alertdialog')).to_have_count(0);assert c.get('/api/placement').json()['state']=='active';checks.append('Custom finish dialog supports Back')
            h={'X-EnglishPro':'1','X-CSRF-Token':c.get('/api/me').json()['csrf']}
            for q in bank():
                r=c.post('/api/placement/answer',headers=h,json={'item_id':q['id'],'choice':(q['key']+1)%4 if q['skill']=='grammar' else q['key']});assert r.status_code==200
            p.evaluate("show('placement')");expect(p.get_by_text('24/24 dijawab',exact=True)).to_be_visible();p.get_by_role('button',name='Selesaikan tes',exact=True).click();p.locator('[data-ep-confirm]').click();expect(p.get_by_role('heading',name='Peta kemampuan awal')).to_be_visible();p.screenshot(path=str(out/'placement_result.png'));checks.append('Completed screening gives per-skill estimates')
            p.get_by_role('button',name='Buka learning path →').click();expect(p.get_by_role('heading',name='Belajar sesuai kebutuhanmu')).to_be_visible();expect(p.locator('.pl-path h2').first).to_have_text('Grammar');p.screenshot(path=str(out/'placement_path_mobile.png'));checks.append('Weakest skill prioritised in personalised path')
            for width in (320,390,768,1440):
                p.set_viewport_size({'width':width,'height':950});p.wait_for_timeout(80);assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
            p.screenshot(path=str(out/'placement_path_desktop.png'));checks.append('Responsive path at four screen widths')
            p.locator('.pl-path-item button').first.click();expect(p.get_by_role('heading',name='Subject–verb agreement')).to_be_visible();p.get_by_role('button',name='Mark complete').click();assert p.evaluate('englishProBack()');expect(p.get_by_role('heading',name='Belajar sesuai kebutuhanmu')).to_be_visible();assert p.locator('.pl-path-item h3').first.inner_text()!='Subject–verb agreement';checks.append('Lesson navigation and completed lesson deprioritised')
            browser.close()
        assert not errors,errors
    (out/'placement_results.json').write_text(json.dumps({'checks':checks,'passed':len(checks),'errors':errors},indent=2));print(json.dumps(checks,indent=2))
if __name__=='__main__':main()
