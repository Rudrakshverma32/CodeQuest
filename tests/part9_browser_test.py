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
        page.locator('[data-nav=adventure]').click();expect(page.get_by_role('heading',name='Quest hall')).to_be_visible();expect(page.get_by_text('CURRENT STREAK')).to_be_visible()
        expect(page.locator('.quest-region')).to_have_count(19);expect(page.locator('.skin-card')).to_have_count(4)
        expect(page.locator('[data-skin=gold]')).to_be_disabled();page.locator('#quest-goal').select_option('2');page.get_by_role('button',name='Save goal').click();expect(page.locator('#toast')).to_contain_text('Daily goal saved')
        for i in ['py-hello','py-vars','py-if','py-loop']:
            page.evaluate('(i)=>location.hash="lesson/"+i',i);expect(page.locator('#answer')).to_be_visible();page.locator('#answer').fill(LESSONS[i]['answer']);page.locator('[data-act=submit]').click();expect(page.locator('#feedback')).to_contain_text('Correct!')
        page.locator('[data-nav=adventure]').click();expect(page.locator('[data-skin=gold]')).to_be_enabled();page.locator('[data-skin=gold]').click();expect(page.locator('[data-skin=gold]')).to_have_text('Equipped');expect(page.locator('.quest-cards').first).to_contain_text('4/2');expect(page.locator('.stat-grid')).to_contain_text('1 day')
        page.locator('.quest-chapters summary').first.click();expect(page.locator('.quest-chapters').first.locator('p').first).to_be_visible()
        page.evaluate('window.scrollTo(0,0)');page.screenshot(path=str(ROOT/'docs/quest-hall-overview.png'));page.screenshot(path=str(ROOT/'docs/quest-hall.png'),full_page=True)
        page.locator('.quest-region').first.get_by_role('link').click();expect(page.get_by_role('heading',name='Python')).to_be_visible();page.locator('[data-nav=adventure]').click();expect(page.locator('[data-skin=gold]')).to_have_text('Equipped')
        page.locator('a[href="#code/py-counter"]').click();expect(page.locator('#source-code')).to_be_visible();page.locator('[data-nav=adventure]').click();expect(page.locator('[data-skin=gold]')).to_have_text('Equipped')
        for width in (360,768,1366,1920):
            page.set_viewport_size({'width':width,'height':800});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
        assert not errors,errors
        print('PASS: daily goal, real submissions, streak and progress, unlocked avatar, region and boss links, persistence, four widths; '+('component + real HTTP relay' if component else 'direct browser HTTP'))
    finally:browser.close();server.shutdown();server.server_close();thread.join()
