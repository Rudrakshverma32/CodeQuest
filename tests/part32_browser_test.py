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
        page.evaluate('location.hash="course/software-engineering"')
        expect(page.get_by_role('heading',name='Software Engineering & System Design mastery path')).to_be_visible()
        expect(page.get_by_text('Core curriculum complete',exact=True)).to_be_visible()
        expect(page.get_by_text('52 lessons',exact=True)).to_be_visible()
        expect(page.get_by_role('heading',name='Chapter 12 · Seat reservation design review')).to_be_visible()
        for width in (360,768,1366,1920):
            page.set_viewport_size({'width':width,'height':800});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
        page.evaluate('location.hash="code/se-studio"')
        expect(page.get_by_role('heading',name='Capstone · The last seat — practice')).to_be_visible()
        page.get_by_role('button',name='Reveal coding hint').click();expect(page.locator('.hint')).to_have_count(1)
        page.locator('#source-code').fill(EXERCISES['se-studio']['solution'])
        page.get_by_role('button',name='Submit code').click();expect(page.locator('#run-status')).to_have_text('Accepted',timeout=90000)
        page.evaluate('location.hash="article/se-mastery-guide"')
        expect(page.locator('#senote')).to_contain_text('0 / 5')
        for w in (360,768,1366):
            page.set_viewport_size({'width':w,'height':850})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
        for i in range(5):page.locator('#senext').click()
        expect(page.locator('#seplain')).to_contain_text('Oversold by 1')
        expect(page.locator('#seguard')).to_contain_text('Sold out')
        page.locator('#seprev').click()
        expect(page.locator('#seguard')).to_contain_text('Retry')
        page.locator('#sereset').click()
        expect(page.locator('#senote')).to_contain_text('0 / 5')
        for label,title in [('Worked examples','Worked design examples'),('24 challenges','Independent practice'),('Assessments','Design reviews')]:
            page.get_by_role('link',name=label,exact=True).click()
            expect(page.locator('main h1')).to_contain_text(title)
        page.evaluate('location.hash="workshop"')
        expect(page.get_by_role('heading',name='My Workshop')).to_be_visible()
        page.locator('#ws-new-name').fill('Systems test')
        page.locator('#ws-template').select_option('se-studio')
        page.get_by_role('button',name='Create project').click()
        expect(page.get_by_role('heading',name='Systems test')).to_be_visible()
        page.locator('#ws-entry').select_option('main.py')
        page.get_by_role('button',name='Run project').click()
        expect(page.locator('#ws-output')).to_contain_text('PASS',timeout=90000)
        with page.expect_download() as dl:page.get_by_role('button',name='Export ZIP').click()
        assert dl.value.suggested_filename.endswith('.zip')
        assert not errors,errors
        print('PASS SE course, widths, hints, grading, guide and project export')
    finally:browser.close();server.shutdown();server.server_close();thread.join()
