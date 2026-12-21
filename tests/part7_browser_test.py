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
        page.locator('[data-nav=workshop]').click();expect(page.get_by_role('heading',name='My Workshop')).to_be_visible();expect(page.locator('#ws-list')).to_contain_text('No projects')
        page.locator('#ws-new-name').fill('Budget quest');page.locator('#ws-template').select_option('budget');page.get_by_role('button',name='Create project').click();expect(page.get_by_role('heading',name='Budget quest')).to_be_visible()
        page.locator('[data-ws-file="main.py"]').click();expect(page.locator('.syntax-keyword').first).to_be_visible();expect(page.locator('.line-gutter')).to_contain_text('3')
        page.locator('#ws-input').fill('10 20 30');page.get_by_role('button',name='Run project').click();expect(page.locator('#ws-run-status')).to_have_text('OK',timeout=30000);expect(page.locator('#ws-output')).to_contain_text('Total: 60; Count: 3')
        page.screenshot(path=str(ROOT/'docs/workshop.png'),full_page=True)
        page.get_by_role('button',name='Save version').click();expect(page.locator('#ws-version option')).to_have_count(1);expect(page.locator('#ws-version')).not_to_have_value('')
        page.locator('#ws-path').fill('src/notes.txt');page.get_by_role('button',name='Add file').click();expect(page.get_by_role('heading',name='src/notes.txt')).to_be_visible();page.locator('#ws-source').fill('My notes <script>not code</script>');expect(page.locator('#ws-save-state')).to_have_text('Saved locally',timeout=10000)
        page.locator('#ws-path').fill('src/renamed.txt');page.get_by_role('button',name='Rename / move').click();expect(page.get_by_role('heading',name='src/renamed.txt')).to_be_visible();expect(page.locator('#ws-source')).to_have_value('My notes <script>not code</script>')
        page.get_by_role('button',name='Save project').click();expect(page.locator('#toast')).to_contain_text('Project saved')
        with page.expect_download() as download:page.get_by_role('button',name='Export ZIP').click()
        import zipfile
        with zipfile.ZipFile(download.value.path()) as z:assert z.read('src/renamed.txt').decode()=='My notes <script>not code</script>'
        page.locator('[data-ws-file="main.py"]').click();page.locator('#ws-source').fill('if True:');page.locator('#ws-source').press('End');page.locator('#ws-source').press('Enter');expect(page.locator('#ws-source')).to_have_value('if True:\n    ');page.locator('#ws-source').press('Tab');expect(page.locator('#ws-source')).to_have_value('if True:\n        ')
        page.once('dialog',lambda d:d.accept());page.get_by_role('button',name='Restore version').click();expect(page.locator('[data-ws-file="src/renamed.txt"]')).to_have_count(0)
        page.locator('[data-ws-file="main.py"]').click();expect(page.locator('#ws-source')).to_have_value('from budget import summary\n\namounts = [int(x) for x in input().split()]\nprint(summary(amounts))\n')
        page.get_by_role('button',name='Duplicate').click();expect(page.get_by_role('heading',name='Budget quest copy')).to_be_visible();page.once('dialog',lambda d:d.accept());page.get_by_role('button',name='Delete project').click();expect(page.get_by_role('heading',name='My Workshop')).to_be_visible();expect(page.locator('#ws-list')).to_contain_text('Budget quest')
        # Import actual exported ZIP, then delete a single file and verify persistence over HTTP.
        page.locator('#ws-new-name').fill('Imported');page.locator('#ws-import').set_input_files(str(download.value.path()));page.get_by_role('button',name='Import ZIP').click();expect(page.get_by_role('heading',name='Imported')).to_be_visible();page.locator('[data-ws-file="src/renamed.txt"]').click();page.once('dialog',lambda d:d.accept());page.get_by_role('button',name='Delete file').click();expect(page.locator('[data-ws-file="src/renamed.txt"]')).to_have_count(0);expect(page.locator('#ws-save-state')).to_have_text('Saved locally',timeout=10000)
        pid=page.evaluate('location.hash.split("/")[1]');req=urllib.request.Request(url+'/api/workshop/action',data=json.dumps({'action':'get','id':pid}).encode(),headers={'Content-Type':'application/json'});assert 'src/renamed.txt' not in json.load(opener.open(req))['files']
        page.get_by_role('button',name='Clear output').click();expect(page.locator('#ws-run-status')).to_have_text('Ready')
        for width in (360,768,1366,1920):
            page.set_viewport_size({'width':width,'height':800});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
        page.evaluate("location.hash='code/py-hello'");expect(page.locator('#source-code')).to_be_visible();expect(page.locator('.line-gutter')).to_be_visible();assert not errors,errors
        print('PASS: create, run, editor, snapshot, autosave, nested file, move, export, restore, duplicate, delete, import, persistence, clear, four widths, existing editor; '+('component + real HTTP relay' if component else 'direct browser HTTP'))
    finally:browser.close();server.shutdown();server.server_close();thread.join()
