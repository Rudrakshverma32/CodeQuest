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
                with opener.open(req,timeout=60) as r:return {'status':r.status,'text':r.read().decode()}
            page.expose_function('bridge',bridge);static=ROOT/'static';html=(static/'index.html').read_text(encoding='utf-8').replace('<link rel="icon" href="/favicon.svg">','').replace('<link rel="stylesheet" href="/styles.css">','<style>'+(static/'styles.css').read_text(encoding='utf-8')+'</style>').replace('<script src="/app.js" defer></script>','');page.set_content(html)
            page.evaluate("""() => {const v={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>v[k]??null,setItem:(k,x)=>v[k]=x}});window.fetch=async(path,o)=>{const r=await window.bridge(path,o?.body?JSON.parse(o.body):null);return {ok:r.status===200,json:async()=>JSON.parse(r.text),text:async()=>r.text}}}""")
            page.evaluate('(() => {'+(static/'app.js').read_text(encoding='utf-8')+'})()')
        else:page.goto(url,timeout=8000)
        expect(page.get_by_role('heading',name='Every great quest starts with code.')).to_be_visible()
        page.locator('[data-nav=elite]').click();expect(page.locator('#elite-results>.panel')).to_have_count(6)
        page.screenshot(path=str(ROOT/'docs/elite-academy.png'),full_page=True)
        page.locator('#elite-search').fill('window');expect(page.locator('#elite-results>.panel')).to_have_count(1)
        page.locator('#elite-search').fill('no such topic');expect(page.locator('#elite-results')).to_contain_text('No matching')
        page.locator('#elite-search').fill('');page.locator('#elite-course').select_option('python');expect(page.locator('#elite-results>.panel')).to_have_count(2)
        page.locator('#elite-status').select_option('project');expect(page.locator('#elite-results>.panel')).to_have_count(1)
        page.locator('#elite-results a[href="#lesson/py-counter"]').click();expect(page.get_by_role('heading',name='Checkpoint: word frequency report')).to_be_visible()
        page.locator('#answer').fill(LESSONS['py-counter']['answer']);page.get_by_role('button',name='Check answer').click();expect(page.locator('#feedback')).to_contain_text('Correct')
        page.locator('[data-nav=elite]').click();page.get_by_role('link',name='Debugging like an engineer',exact=False).click();expect(page.get_by_role('heading',name='Debugging like an engineer')).to_be_visible()
        with page.expect_download() as download:page.get_by_role('button',name='Download guide').click()
        assert download.value.suggested_filename=='codequest-debug.md';assert 'Reproduce the failure' in Path(download.value.path()).read_text(encoding='utf-8')
        page.locator('[data-nav=journeys]').click();expect(page.locator('a.card')).to_have_count(5);page.get_by_role('link',name='AI/ML engineer',exact=False).click();expect(page.get_by_role('heading',name='AI/ML engineer')).to_be_visible();expect(page.get_by_text('Mathematics, NumPy',exact=False)).to_be_visible();page.screenshot(path=str(ROOT/'docs/learning-journey.png'),full_page=True)
        # Verify all journey links, including the roadmap's continue button.
        page.get_by_role('link',name='Continue journey').click();expect(page.get_by_role('heading',name='Variables and values')).to_be_visible()
        page.locator('[data-nav=settings]').click();page.get_by_role('button',name='Run connection check').click();expect(page.locator('#diagnostic-results')).to_contain_text('PASS · Local HTTP health',timeout=60000);expect(page.locator('#diagnostic-results')).to_contain_text('PASS · Static assets');expect(page.locator('#diagnostic-results')).to_contain_text('PASS · Learning API');expect(page.locator('#diagnostic-results')).to_contain_text('Isolated runtimes');page.screenshot(path=str(ROOT/'docs/connection-check.png'),full_page=True)
        # No requirement to enable native Windows code execution.
        if 'PASS · Isolated runtimes' in page.locator('#diagnostic-results').inner_text():
            page.evaluate("location.hash='code/py-counter'");expect(page.locator('#runtime-status')).to_contain_text('available',timeout=30000);page.locator('#source-code').fill(EXERCISES['py-counter']['solution']);page.get_by_role('button',name='Submit code').click();expect(page.locator('#run-status')).to_have_text('Accepted',timeout=45000)
            page.locator('[data-nav=elite]').click();page.locator('#elite-status').select_option('solved');expect(page.locator('#elite-results>.panel')).to_have_count(1)
        for width in (360,768,1366,1920):
            page.set_viewport_size({'width':width,'height':800});page.locator('[data-nav=elite]').click();assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
        assert not errors,errors
        print('PASS: Elite filters, theory submission, guide download, 5 roadmaps, continue navigation, diagnostics, coding if available, responsive layouts; '+('browser component + real HTTP relay (not direct browser networking)' if component else 'direct browser HTTP'))
    finally:browser.close();server.shutdown();server.server_close();thread.join()
