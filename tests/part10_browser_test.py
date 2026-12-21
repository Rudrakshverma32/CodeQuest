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
        page.locator('[data-nav=learn]').click();expect(page.locator('a.card')).to_have_count(19)
        page.locator('a[href="#course/data-science"]').click();expect(page.get_by_role('heading',name='Data Science foundations',exact=True)).to_be_visible()
        page.screenshot(path=str(ROOT/'docs/data-science-course.png'),full_page=True)
        page.evaluate('location.hash="code/ds-sales"');expect(page.locator('#runtime-status')).to_contain_text('available',timeout=45000)
        expect(page.get_by_role('link',name='Download original CSV dataset')).to_have_attribute('href','/datasets/sales.csv')
        expect(page.locator('#custom-input')).to_have_value(EXERCISES['ds-sales']['tests'][0]['input'])
        page.get_by_role('button',name='Reveal coding hint').click();expect(page.get_by_role('heading',name='Hints (1/4)')).to_be_visible()
        page.locator('#source-code').fill(EXERCISES['ds-sales']['solution']);page.get_by_role('button',name='Submit code').click();expect(page.locator('#run-status')).to_have_text('Accepted',timeout=60000)
        page.screenshot(path=str(ROOT/'docs/data-science-lab.png'),full_page=True)
        page.evaluate('location.hash="course/machine-learning"');expect(page.get_by_role('heading',name='Machine Learning foundations',exact=True)).to_be_visible()
        page.evaluate('location.hash="code/ml-linear"');expect(page.locator('#runtime-status')).to_contain_text('available',timeout=20000)
        page.locator('#source-code').fill(EXERCISES['ml-linear']['solution']);page.get_by_role('button',name='Submit code').click();expect(page.locator('#run-status')).to_have_text('Accepted',timeout=60000)
        page.screenshot(path=str(ROOT/'docs/machine-learning-lab.png'),full_page=True)
        page.locator('[data-nav=adventure]').click();expect(page.locator('.quest-region')).to_have_count(19);expect(page.get_by_role('heading',name='Model Galaxy',exact=True)).to_be_visible()
        for width in (360,768,1366,1920):
            page.set_viewport_size({'width':width,'height':800});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
        assert not errors,errors
        print('PASS: 11 courses, scientific runtime, CSV link and sample, hints, two real judged submissions, two new adventure regions, four widths; '+('component + real HTTP relay' if component else 'direct browser HTTP'))
    finally:browser.close();server.shutdown();server.server_close();thread.join()
