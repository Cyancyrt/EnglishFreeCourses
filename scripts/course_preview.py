"""Exercise expanded course UI against real FastAPI endpoints using Chromium."""
import json,sys,tempfile,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright,expect
from englishpro.app import create_app
from englishpro.course_data import LESSONS

def main():
    out=ROOT/'output/browser';out.mkdir(exist_ok=True,parents=True);checks=[];errors=[]
    by={r['title']:r for r in LESSONS}
    with tempfile.TemporaryDirectory() as tmp,TestClient(create_app(app_db=Path(tmp)/'app.sqlite',mode='preview')) as client,sync_playwright() as pw:
        def bridge(src,req):
            r=client.request(req['method'],req['path'],headers=req['headers'],content=req.get('body'));return {'status':r.status_code,'text':r.text}
        browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':1440,'height':1000});page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:(errors.append('native dialog'),d.dismiss()));page.expose_binding('asgiBridge',bridge)
        page.set_content('<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"></head><body><div id="app"></div><div id="toast" role="status"></div></body></html>')
        page.add_style_tag(content=(ROOT/'englishpro/web/assets/app.css').read_text());page.evaluate('''() => {window.fetch=async (path,opts={})=>{const r=await window.asgiBridge({path,method:opts.method||'GET',headers:opts.headers||{},body:opts.body||null});return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>JSON.parse(r.text)}}}''');page.add_script_tag(content=(ROOT/'englishpro/web/assets/app.js').read_text())
        page.get_by_role('button',name='New here? Create account').click();page.get_by_label('Username').fill('coursebrowser');page.get_by_label('Display name').fill('Alex Morgan');page.get_by_label('Password',exact=True).fill('course-password-123');page.get_by_role('button',name='Create account',exact=True).click();page.get_by_role('button',name='Nanti saja',exact=True).click();page.get_by_role('button',name='English course',exact=True).click();expect(page.get_by_role('heading',name='Kursus EnglishPro')).to_be_visible();expect(page.get_by_text('296 materi baru')).to_be_visible();page.screenshot(path=str(out/'course_dashboard.png'));checks.append('Course catalogue and recommendation visible')
        page.locator('#coursefilters select[name=skill]').select_option('Grammar');page.locator('#coursefilters input[name=q]').fill('Present continuous');page.locator('#coursefilters button').click();expect(page.locator('#coursecatalog .course-card')).to_have_count(2);checks.append('Skill and text filter')
        r=by['Present continuous'];page.locator('#coursecatalog [data-course-item="'+r['id']+'"]').click();expect(page.get_by_role('heading',name='Present continuous',exact=True)).to_be_visible();expect(page.get_by_role('heading',name='Inti materi, langkah demi langkah')).to_be_visible();page.screenshot(path=str(out/'course_grammar_desktop.png'));checks.append('Expanded core rules and examples')
        for i,q in enumerate(r['questions']):page.locator(f'#coursequiz input[name=q{i}][value="{(q["key"]+1)%4}"]').check()
        page.get_by_role('button',name='Periksa jawaban',exact=True).click();expect(page.get_by_role('heading',name='Hasil 0/2')).to_be_visible();expect(page.locator('.course-wrong')).to_have_count(2);checks.append('Incorrect answers show explanation')
        for i,q in enumerate(r['questions']):page.locator(f'#coursequiz input[name=q{i}][value="{q["key"]}"]').check()
        page.get_by_role('button',name='Periksa jawaban',exact=True).click();expect(page.get_by_role('heading',name='Hasil 2/2')).to_be_visible();expect(page.locator('.course-correct')).to_have_count(2);page.screenshot(path=str(out/'course_feedback.png'));checks.append('Correct answers also show explanation')
        assert page.evaluate('englishProBack()');expect(page.get_by_role('heading',name='Kursus EnglishPro')).to_be_visible();expect(page.locator('#coursecatalog [data-course-item="'+r['id']+'"]').locator('..').get_by_text('Latihan tuntas')).to_be_visible();checks.append('Back and persisted completion')
        r=by['Academic research and evidence'];page.evaluate('(id)=>show("courseDetail",id)',r['id']);expect(page.get_by_role('heading',name=r['title'])).to_be_visible();expect(page.locator('.course-lexical article')).to_have_count(10);page.screenshot(path=str(out/'course_vocabulary_desktop.png'));checks.append('Thematic bilingual lexical entries')
        r=by['The difference between access and use'];page.evaluate('(id)=>show("courseDetail",id)',r['id']);expect(page.get_by_role('heading',name=r['title'])).to_be_visible();expect(page.locator('.course-question')).to_have_count(3);checks.append('Long passage and multiple questions')
        r=by['Argumentative essays: claim and evidence'];page.evaluate('(id)=>show("courseDetail",id)',r['id']);expect(page.get_by_role('heading',name=r['title'])).to_be_visible();page.get_by_text('Lihat model jawaban dan kriteria self-review',exact=True).click();expect(page.locator('.course-model')).to_be_visible();checks.append('Writing model and checklist')
        for width in (320,360,390,768,1440):
            page.set_viewport_size({'width':width,'height':844});page.wait_for_timeout(100);assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
        checks.append('Reader responsive at five widths')
        page.set_viewport_size({'width':390,'height':844});page.evaluate('(id)=>show("courseDetail",id)',by['Present continuous']['id']);expect(page.get_by_role('heading',name='Present continuous',exact=True)).to_be_visible();page.screenshot(path=str(out/'course_grammar_mobile.png'))
        page.evaluate('(id)=>show("courseDetail",id)',by['Academic research and evidence']['id']);expect(page.get_by_role('heading',name='Academic research and evidence')).to_be_visible();page.screenshot(path=str(out/'course_vocabulary_mobile.png'));assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');checks.append('Mobile vocabulary layout')
        page.evaluate('()=>show("course")');expect(page.get_by_role('heading',name='Kursus EnglishPro')).to_be_visible()
        page.locator('#coursefilters select[name=skill]').select_option('Grammar');page.locator('#coursefilters select[name=chapter]').select_option('Foundations and syntax');page.locator('#coursefilters input[name=q]').fill('');page.locator('#coursefilters button').click();expect(page.locator('#coursecatalog .course-card')).to_have_count(10);checks.append('Grammar chapter filter')
        page.locator('#coursecatalog [data-course-item="grammar-001"]').click();expect(page.get_by_role('heading',name='Words, phrases, clauses and sentences',exact=True)).to_be_visible();expect(page.get_by_text('Batasan, pengecualian dan variasi',exact=True)).to_be_visible();expect(page.get_by_text('Referensi topik',exact=True)).to_be_visible();checks.append('Deep grammar rules and references')
        page.screenshot(path=str(out/'grammar_deep_mobile.png'),full_page=True);page.set_viewport_size({'width':1440,'height':1000});page.screenshot(path=str(out/'grammar_deep_desktop.png'));checks.append('Grammar reader screenshots')
        for width in (320,390,768,1440):
            page.set_viewport_size({'width':width,'height':844});page.wait_for_timeout(100);assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
        checks.append('Grammar responsive at four widths')
        # Scholarship goal dashboard and both lesson renderers.
        page.set_viewport_size({'width':1440,'height':1000});page.evaluate('()=>show("course")');expect(page.get_by_role('heading',name='TOEFL iBT 5.5+')).to_be_visible();expect(page.get_by_text('Bukti latihan kursus',exact=True)).to_be_visible();page.locator('.scholarship-panel').screenshot(path=str(out/'scholarship_goal.png'));checks.append('Target dashboard and transparent evidence')
        page.evaluate('()=>show("courseDetail","grammar-085")');expect(page.get_by_text('Predikat finit',exact=True)).to_be_visible();page.get_by_role('button',name='Mini kamus ↓').click();expect(page.locator('#mini-kamus summary')).to_be_focused();page.locator('#mini-kamus').screenshot(path=str(out/'glossary_desktop.png'));checks.append('Course contextual glossary and jump')
        page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(350);assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.locator('#mini-kamus').screenshot(path=str(out/'glossary_mobile.png'));page.locator('#mini-kamus summary').click();expect(page.locator('#mini-kamus details')).not_to_have_attribute('open','');page.get_by_role('button',name='Mini kamus ↓').click();expect(page.locator('#mini-kamus details')).to_have_attribute('open','');checks.append('Responsive glossary disclosure')
        page.evaluate('()=>show("detail","lesson-001")');expect(page.locator('#mini-kamus')).to_be_visible();expect(page.locator('#mini-kamus dt').first).to_be_visible();checks.append('Legacy lesson glossary')
        page.evaluate('()=>show("courseDetail","sch-006")');expect(page.get_by_role('heading',name='Latihan mendengarkan')).to_be_visible();expect(page.get_by_text('Buka transcript setelah mendengarkan')).to_be_visible();page.evaluate('()=>{window.EnglishProAndroid={speakWord:t=>window.lastSpeech=t,stopPronunciation:()=>{}}}');page.get_by_role('button',name='Dengarkan naskah').click();assert page.evaluate('window.lastSpeech.length>120');checks.append('Long TTS text passed to mocked native bridge (not device audio)')
        browser.close();assert not errors,errors
    (out/'course_browser_results.json').write_text(json.dumps({'passed':len(checks),'checks':checks,'errors':errors},indent=2));print('\n'.join(checks))
if __name__=='__main__':main()
