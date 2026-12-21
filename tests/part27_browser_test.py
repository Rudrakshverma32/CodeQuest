"""Direct Chromium acceptance test, or explicit component bridge for restricted environments.
The bridge uses actual HTTP via Python, NOT direct browser-to-server networking.
"""
import sys,tempfile,threading,shutil,json,urllib.request,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import make_server, LESSONS
from engine.jobs import EXERCISES
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
component='--component' in sys.argv
with tempfile.TemporaryDirectory() as t,sync_playwright() as p:
    server=make_server(0,Path(t)/'db');thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();url=f'http://127.0.0.1:{server.server_port}'
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    exe=shutil.which('chromium') or shutil.which('chromium-browser')
    kwargs={'headless':True};
    if exe:kwargs['executable_path']=exe
    if sys.platform=='linux' and os.geteuid()==0:kwargs['args']=['--no-sandbox']
    browser=p.chromium.launch(**kwargs);page=browser.new_page(viewport={'width':1366,'height':768},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    try:
        if component:
            def bridge(path,body=None):
                assert path.startswith('/') and not path.startswith('//')
                req=urllib.request.Request(url+path,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'})
                try:
                    with opener.open(req,timeout=60) as r:return {'status':r.status,'text':r.read().decode()}
                except urllib.error.HTTPError as e:return {'status':e.code,'text':e.read().decode()}
            page.expose_function('bridge',bridge);static=ROOT/'static';html=(static/'index.html').read_text(encoding='utf-8').replace('<link rel="icon" href="/favicon.svg">','').replace('<link rel="stylesheet" href="/styles.css">','<style>'+(static/'styles.css').read_text(encoding='utf-8')+'</style>').replace('<script src="/app.js" defer></script>','');page.set_content(html)
            page.evaluate("""() => {const v={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>v[k]??null,setItem:(k,x)=>v[k]=x}});window.fetch=async(path,o)=>{const r=await window.bridge(path,o?.body?JSON.parse(o.body):null);return {ok:r.status===200,json:async()=>JSON.parse(r.text),text:async()=>r.text}}}""")
            page.evaluate('(() => {'+(static/'app.js').read_text(encoding='utf-8')+'})()')
        else:page.goto(url,timeout=8000)
        expect(page.get_by_role('heading',name='Every great quest starts with code.')).to_be_visible()
        page.evaluate('location.hash="course/sql"')
        expect(page.get_by_role('heading',name='SQL mastery path')).to_be_visible()
        expect(page.get_by_text('Core curriculum complete',exact=True)).to_be_visible()
        expect(page.get_by_text('100 lessons',exact=True)).to_be_visible()
        expect(page.get_by_role('heading',name='Chapter 16 · Applied mastery')).to_be_visible()
        page.screenshot(path=str(ROOT/'docs/part27-sql-course.png'))
        for width in (360,768,1366,1920):
            page.set_viewport_size({'width':width,'height':800});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
        page.evaluate('location.hash="code/sql-store"')
        expect(page.get_by_role('heading',name='Capstone · THREADLY sales audit — practice')).to_be_visible()
        page.locator('.sql-data').first.locator('summary').first.click()
        page.get_by_text('products (6)',exact=True).click()
        expect(page.get_by_role('cell',name='Dune',exact=True)).to_be_visible()
        page.screenshot(path=str(ROOT/'docs/part27-sql-lab.png'))
        page.get_by_role('button',name='Reveal coding hint').click();expect(page.locator('.hint')).to_have_count(1)
        page.locator('#source-code').fill(EXERCISES['sql-store']['solution'])
        page.get_by_role('button',name='Submit code').click();expect(page.locator('#run-status')).to_have_text('Accepted',timeout=90000)
        page.evaluate('location.hash="code/sql-transfer"')
        expect(page.locator('#custom-input')).to_have_value('Edit A')
        page.locator('#source-code').fill(EXERCISES['sql-transfer']['solution'])
        page.get_by_role('button',name='Submit code').click()
        expect(page.locator('#run-status')).to_have_text('Accepted',timeout=60000)
        page.evaluate('location.hash="article/sql-mastery-guide"')
        expect(page.get_by_role('heading',name='SQL mastery checklist and THREADLY sales audit')).to_be_visible()
        with page.expect_download() as dl:page.get_by_role('button',name='Download guide').click()
        assert dl.value.suggested_filename=='codequest-sql-mastery-guide.md'
        page.screenshot(path=str(ROOT/'docs/part27-sql-mastery.png'))
        page.evaluate('location.hash="workshop"')
        expect(page.get_by_role('heading',name='My Workshop')).to_be_visible()
        page.locator('#ws-new-name').fill('Sales audit')
        page.locator('#ws-template').select_option('sql-threadly')
        page.get_by_role('button',name='Create project').click()
        expect(page.get_by_role('heading',name='Sales audit')).to_be_visible()
        page.locator('#ws-entry').select_option('main.py')
        page.get_by_role('button',name='Run project').click()
        expect(page.locator('#ws-output')).to_contain_text('PASS',timeout=90000)
        with page.expect_download() as dl:page.get_by_role('button',name='Export ZIP').click()
        assert dl.value.suggested_filename.endswith('.zip')
        assert not errors,errors
        print('PASS SQL course, widths, hints, grading, guide and project export')
    finally:browser.close();server.shutdown();server.server_close();thread.join()
