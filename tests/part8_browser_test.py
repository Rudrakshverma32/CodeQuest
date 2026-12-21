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
        page.locator('[data-nav=mentor]').click();expect(page.get_by_role('heading',name='Pixel Mentor')).to_be_visible()
        page.locator('#mentor-question').fill('How does binary search work?');page.get_by_role('button',name='Ask mentor',exact=True).click();expect(page.locator('#mentor-response')).to_contain_text('Binary search requires sorted data')
        page.screenshot(path=str(ROOT/'docs/pixel-mentor.png'),full_page=True)
        page.locator('#mentor-mode').select_option('debug');page.locator('#mentor-error').fill('NameError: x is not defined');page.get_by_role('button',name='Ask mentor',exact=True).click();expect(page.locator('#mentor-response')).to_contain_text('Unknown identifier')
        page.locator('#mentor-mode').select_option('review');page.locator('#mentor-language').select_option('python');page.locator('#mentor-code').fill('def f(x=[]):\n    return x');page.get_by_role('button',name='Ask mentor',exact=True).click();expect(page.locator('#mentor-response')).to_contain_text('mutable default')
        page.locator('#mentor-mode').select_option('hint');page.locator('#mentor-lesson').select_option('py-vars');page.get_by_role('button',name='Ask mentor',exact=True).click();expect(page.locator('#mentor-response')).to_contain_text('First conceptual hint')
        page.locator('#mentor-mode').select_option('practice');page.get_by_role('button',name='Ask mentor',exact=True).click();expect(page.locator('#mentor-response')).to_contain_text('Suggested practice')
        page.get_by_role('button',name='Detect local models').click();expect(page.locator('#mentor-model-status')).not_to_contain_text('Not checked')
        page.get_by_role('button',name='Clear form').click();expect(page.locator('#mentor-question')).to_have_value('');expect(page.locator('#mentor-response')).to_contain_text('Choose a mode')
        page.evaluate("location.hash='code/py-hello'");expect(page.locator('#source-code')).to_be_visible();page.locator('#source-code').fill('print(unknown)');page.get_by_role('button',name='Run code',exact=True).click();expect(page.locator('#run-status')).to_have_text('Runtime Error',timeout=30000);page.get_by_role('button',name='Ask Pixel Mentor').click();expect(page.locator('#mentor-code')).to_have_value('print(unknown)');expect(page.locator('#mentor-error')).to_contain_text('NameError');expect(page.locator('#mentor-lesson')).to_have_value('py-hello');page.get_by_role('button',name='Ask mentor',exact=True).click();expect(page.locator('#mentor-response')).to_contain_text('Unknown identifier')
        page.locator('[data-nav=workshop]').click();expect(page.get_by_role('heading',name='My Workshop')).to_be_visible();page.locator('#ws-new-name').fill('Mentor context');page.locator('#ws-template').select_option('python');page.get_by_role('button',name='Create project').click();expect(page.locator('#ws-source')).to_be_visible();page.locator('[data-ws-file="main.py"]').click();page.locator('#ws-source').fill('print(123)');page.get_by_role('button',name='Ask Pixel Mentor').click();expect(page.locator('#mentor-code')).to_have_value('print(123)');expect(page.locator('#mentor-lesson')).to_have_value('');expect(page.locator('#mentor-language')).to_have_value('python')
        for width in (360,768,1366,1920):
            page.set_viewport_size({'width':width,'height':800});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
        assert not errors,errors
        print('PASS: all five modes, detection, clear, actual runner error transfer, workshop context, four widths; '+('component + real HTTP relay' if component else 'direct browser HTTP'))
    finally:browser.close();server.shutdown();server.server_close();thread.join()
