"""Optional real Chromium browser integration; uses isolated account DB, no release changes."""
import json, pathlib, tempfile, threading, time, socket, sys, os
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from playwright.sync_api import sync_playwright, expect
import uvicorn
from englishpro.app import create_app
from englishpro.core import connect,create_user

def main():
    output=ROOT/'output/browser';output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        db=pathlib.Path(tmp)/'app.sqlite';app=create_app(app_db=db,mode='preview')
        with connect(db) as c:create_user(c,'browseradmin','Browser Administrator','browser-password-123','admin')
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        server=uvicorn.Server(uvicorn.Config(app,host='127.0.0.1',port=port,log_level='warning',proxy_headers=False));t=threading.Thread(target=server.run,daemon=True);t.start()
        for _ in range(100):
            if server.started:break
            time.sleep(.05)
        assert server.started
        errors=[];checks=[]
        try:
            with sync_playwright() as pw:
                executable=os.getenv('CHROMIUM_PATH') or ('/usr/bin/chromium' if pathlib.Path('/usr/bin/chromium').exists() else None)
                browser=pw.chromium.launch(executable_path=executable,headless=True,args=['--no-sandbox'] if executable else [])
                page=browser.new_page(viewport={'width':1440,'height':1000});page.on('pageerror',lambda e:errors.append(str(e)));page.on('console',lambda m:errors.append(m.text) if m.type=='error' and '401 (Unauthorized)' not in m.text else None)
                page.goto(f'http://127.0.0.1:{port}/');expect(page.get_by_role('heading',name='Welcome back')).to_be_visible();page.screenshot(path=str(output/'login.png'));checks.append('Login screen renders')
                page.get_by_role('button',name='New here? Create account').click();page.get_by_label('Username').fill('browserstudent');page.get_by_label('Display name').fill('Alex Morgan');page.get_by_label('Password',exact=True).fill('browser-password-123');page.get_by_role('button',name='Create account',exact=True).click();page.get_by_role('button',name='Nanti saja',exact=True).click();expect(page.get_by_role('heading',name='Good to see you, Alex Morgan.')).to_be_visible();page.screenshot(path=str(output/'dashboard.png'));checks.append('Registration, authenticated dashboard, real content counts')
                page.get_by_role('button',name='Content library').click();expect(page.get_by_role('heading',name='Content library')).to_be_visible();page.locator('select[name=kind]').select_option('lesson');page.get_by_role('button',name='Search',exact=True).click();expect(page.get_by_role('heading',name='63 results')).to_be_visible();page.locator('[data-item="lesson-001"]').click();expect(page.get_by_role('heading',name='Subject–verb agreement')).to_be_visible();page.get_by_role('button',name='Save for later').click();expect(page.get_by_role('button',name='Remove bookmark')).to_be_visible();page.get_by_role('button',name='Mark complete').click();expect(page.get_by_role('button',name='Mark incomplete')).to_be_visible();page.get_by_role('button',name='Saved items').click();expect(page.get_by_role('heading',name='Subject–verb agreement')).to_be_visible();checks.append('Library filter, read, bookmark, complete, saved page')
                page.get_by_role('button',name='Content library').click();page.locator('select[name=kind]').select_option('question');page.get_by_role('button',name='Search',exact=True).click();page.locator('[data-item="question-001"]').click();expect(page.get_by_role('heading',name='Practice question')).to_be_visible();page.locator('input[name=choice][value="1"]').check();page.get_by_role('button',name='Check answer').click();expect(page.get_by_text('Correct. Answer: B')).to_be_visible();page.screenshot(path=str(output/'practice.png'));checks.append('Server-side scoring and feedback')
                page.get_by_role('button',name='Content library').click();page.locator('select[name=kind]').select_option('transcript');page.locator('input[name=q]').fill('Library announcement');page.get_by_role('button',name='Search',exact=True).click();page.locator('[data-item="transcript-001"]').click();expect(page.locator('audio')).to_be_visible();page.wait_for_function('document.querySelector("audio")?.readyState >= 1');assert page.locator('audio').evaluate('(el)=>el.duration')>0;checks.append('Authenticated audio media loaded')
                page.get_by_role('button',name='Vocabulary',exact=True).click();page.get_by_label('Find a word').fill('analysis');page.get_by_role('button',name='Search',exact=True).click();expect(page.get_by_text('analysis',exact=True)).to_be_visible();expect(page.get_by_text('AH0 N AE1 L AH0 S AH0 S',exact=False)).to_be_visible();checks.append('Vocabulary search with local lexicon')
                for track in ['TOEFL','IELTS','TOEIC']:
                    page.get_by_role('button',name=track+' pathway').click();expect(page.get_by_role('heading',name=track+' pathway')).to_be_visible();expect(page.get_by_role('heading',name=('634 results' if track=='TOEFL' else '408 results' if track=='IELTS' else '583 results'))).to_be_visible()
                checks.append('All three exam routes render')
                page.get_by_role('button',name='My account').click();page.get_by_label('Preferred track').select_option('IELTS');page.get_by_role('button',name='Save changes').click();expect(page.get_by_label('Preferred track')).to_have_value('IELTS');page.reload();expect(page.get_by_role('button',name='Continue IELTS')).to_be_visible();checks.append('Persistent profile and session after reload')
                page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(300);page.screenshot(path=str(output/'mobile.png'));assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');page.get_by_role('button',name='Toggle navigation').click();page.get_by_role('button',name='Content library').click();expect(page.get_by_role('heading',name='Content library')).to_be_visible();assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');checks.append('Mobile dashboard and library without horizontal overflow')
                page.get_by_role('button',name='Toggle navigation').click();page.get_by_role('button',name='Sign out').click();expect(page.get_by_role('heading',name='Welcome back')).to_be_visible();page.set_viewport_size({'width':1440,'height':1000});page.get_by_label('Username').fill('browseradmin');page.get_by_label('Password',exact=True).fill('browser-password-123');page.get_by_role('button',name='Sign in',exact=True).click();expect(page.get_by_role('heading',name='Good to see you, Browser Administrator.')).to_be_visible();page.get_by_role('button',name='User management').click();expect(page.get_by_role('heading',name='User management')).to_be_visible();expect(page.get_by_text('browserstudent',exact=True)).to_be_visible();page.get_by_role('button',name='Data sources').click();expect(page.get_by_text('135,166',exact=True)).to_be_visible();page.get_by_role('button',name='Content review').click();expect(page.get_by_role('heading',name='Content review')).to_be_visible();expect(page.get_by_text('lesson-001 · lesson')).to_be_visible();page.screenshot(path=str(output/'admin.png'));checks.append('Admin login, users, actual source counts, review queue')
                browser.close()
            # Failed login on initial /me is intentional; no other console or page error expected.
            assert not errors,errors
            (output/'results.json').write_text(json.dumps({'passed':len(checks),'checks':checks,'unexpected_errors':errors,'browser':'Chromium','fixture_accounts_only':True},indent=2),encoding='utf8');print(json.dumps({'passed':len(checks),'checks':checks},indent=2))
        finally:server.should_exit=True;t.join(10)
if __name__=='__main__':main()
