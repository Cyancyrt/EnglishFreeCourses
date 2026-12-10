"""Real Chromium UI acceptance using isolated fixture DB (after compact restore)."""
import sys,tempfile,socket,threading,time,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
from test_reference import fixture
from englishpro.app import create_app
from englishpro.core import connect,create_user
import uvicorn
from playwright.sync_api import sync_playwright,expect

def main():
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp);fixture(p/'content.sqlite');app=create_app(content_db=p/'content.sqlite',app_db=p/'app.sqlite',mode='preview')
        with connect(p/'app.sqlite') as db:create_user(db,'referenceuser','Reference User','reference-pass-123','admin')
        with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
        server=uvicorn.Server(uvicorn.Config(app,host='127.0.0.1',port=port,log_level='warning'));thread=threading.Thread(target=server.run,daemon=True);thread.start()
        try:
            for _ in range(100):
                if server.started:break
                time.sleep(.05)
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(f'http://127.0.0.1:{port}/');page.get_by_label('Username').fill('referenceuser');page.get_by_label('Password',exact=True).fill('reference-pass-123');page.get_by_role('button',name='Sign in',exact=True).click();page.get_by_role('button',name='Reference library').click();expect(page.get_by_role('heading',name='Reference Library',exact=True)).to_be_visible();expect(page.locator('.ref-table tbody tr')).to_have_count(25)
                page.get_by_role('button',name='Berikutnya').click();expect(page.get_by_text('26–50 dari 100 entri')).to_be_visible();page.locator('#ref-category').select_option('irregular');page.locator('#ref-query').fill('went');expect(page.locator('.ref-table tbody tr')).to_have_count(1);expect(page.get_by_role('cell',name='gone',exact=True)).to_be_visible()
                page.locator('#ref-recall').check();expect(page.get_by_role('cell',name='gone',exact=True)).to_have_count(0);page.get_by_role('button',name='Lihat',exact=True).click();expect(page.get_by_role('cell',name='gone',exact=True)).to_be_visible();page.get_by_role('checkbox',name='Hafal',exact=True).check();expect(page.get_by_text('1 / 561 ditandai hafal')).to_be_visible();page.locator('#ref-status').select_option('unknown');expect(page.get_by_text('Tidak ada entri yang cocok. Ubah pencarian atau filter.')).to_be_visible()
                page.reload();page.get_by_role('button',name='Reference library').click();page.locator('#ref-category').select_option('all');page.locator('#ref-status').select_option('known');expect(page.get_by_role('rowheader',name='go',exact=True)).to_be_visible();expect(page.get_by_role('checkbox',name='Hafal',exact=True)).to_be_checked()
                page.locator('#ref-clear').click();page.set_viewport_size({'width':390,'height':844});page.get_by_role('button',name='Toggle navigation').click();page.get_by_role('button',name='Reference library').click();page.locator('#ref-category').select_option('pronouns');expect(page.locator('.ref-table tbody tr')).to_have_count(9);assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),page.evaluate('document.documentElement.scrollWidth');assert page.locator('.ref-scroll').evaluate('el=>el.scrollWidth > el.clientWidth');assert not errors,errors
                browser.close();print('PASS: Chromium desktop/mobile, real login, navigation, pagination, bilingual search, recall, reveal, known filter, local persistence, bounded mobile table; no page errors.')
        finally:server.should_exit=True;thread.join(5)
if __name__=='__main__':main()
