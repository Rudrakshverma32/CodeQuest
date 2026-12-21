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
        page.locator('[data-nav=elite]').click();expect(page.get_by_role('heading',name='Elite Academy')).to_be_visible()
        page.locator('#elite-search').fill('Dijkstra');expect(page.locator('#elite-results')).to_contain_text('Dijkstra shortest paths')
        page.locator('#elite-results').get_by_role('link',name='Challenge').click();expect(page.locator('#runtime-status')).to_contain_text('available',timeout=90000)
        page.get_by_role('button',name='Reveal coding hint').click();expect(page.locator('.hint')).to_have_count(1)
        page.locator('#source-code').fill(EXERCISES['dsa-dijkstra']['solution']);page.get_by_role('button',name='Submit code').click();expect(page.locator('#run-status')).to_have_text('Accepted',timeout=90000)
        page.screenshot(path=str(ROOT/'docs/part12-dijkstra.png'),full_page=True)
        page.locator('[data-nav=elite]').click();page.get_by_role('link',name='Git and command-line essentials',exact=False).click();expect(page.get_by_role('heading',name='Git and command-line essentials')).to_be_visible()
        with page.expect_download() as dl:page.get_by_role('button',name='Download guide').click()
        assert dl.value.suggested_filename=='codequest-git-cli.md'
        page.evaluate('location.hash="workshop"');expect(page.locator('#ws-template')).to_be_visible();page.locator('#ws-new-name').fill('Library capstone');page.locator('#ws-template').select_option('library');page.get_by_role('button',name='Create project').click();expect(page.get_by_role('heading',name='Library capstone',exact=True)).to_be_visible()
        page.locator('#ws-input').fill('ADD A Algorithms\nBORROW A\nREPORT\nQUIT\n');page.get_by_role('button',name='Run project').click();expect(page.locator('#ws-output')).to_contain_text('Total: 1; Borrowed: 1',timeout=30000)
        page.screenshot(path=str(ROOT/'docs/part12-library.png'),full_page=True)
        for width in (360,768,1366,1920):
            page.set_viewport_size({'width':width,'height':800});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
        page.evaluate('location.hash="workshop"');expect(page.locator('#ws-template')).to_be_visible();page.locator('#ws-new-name').fill('Quiz capstone');page.locator('#ws-template').select_option('webquiz');page.get_by_role('button',name='Create project').click();expect(page.get_by_role('heading',name='Quiz capstone',exact=True)).to_be_visible()
        with page.expect_download() as dl:page.get_by_role('button',name='Export ZIP').click()
        from engine.workshop import TEMPLATES
        import zipfile
        with zipfile.ZipFile(dl.value.path()) as z:
            assert {n:z.read(n).decode() for n in z.namelist()}==TEMPLATES['webquiz']
            files={n:z.read(n).decode() for n in z.namelist()}
        # Exercise exported original DOM code in Chromium with its own CSS; not an in-app live preview.
        quiz=browser.new_page(viewport={'width':800,'height':650});quiz_errors=[];quiz.on('pageerror',lambda e:quiz_errors.append(str(e)))
        quiz.set_content(files['index.html'].replace('<link rel="stylesheet" href="style.css">','<style>'+files['style.css']+'</style>').replace('<script defer src="quiz.js"></script>',''))
        quiz.add_script_tag(content=files['quiz.js']);expect(quiz.locator('#next')).to_be_disabled()
        for choice in ['Queue','False','addEventListener']:
            quiz.get_by_role('button',name=choice,exact=True).click();expect(quiz.locator('#feedback')).to_contain_text('Correct!');expect(quiz.locator('#answers button').first).to_be_disabled();quiz.locator('#next').click()
        expect(quiz.locator('#question')).to_have_text('Score: 3/3');quiz.locator('#restart').click()
        for choice in ['Stack','42','querySelector']:
            quiz.get_by_role('button',name=choice,exact=True).click();expect(quiz.locator('#feedback')).to_contain_text('Not quite.');quiz.locator('#next').click()
        expect(quiz.locator('#question')).to_have_text('Score: 0/3');quiz.locator('#restart').click();quiz.set_viewport_size({'width':360,'height':640});assert quiz.evaluate('document.documentElement.scrollWidth <= innerWidth');quiz.screenshot(path=str(ROOT/'docs/part12-webquiz.png'),full_page=True)
        assert not errors,errors;assert not quiz_errors,quiz_errors
        print('PASS: Elite filter and guide download; real Dijkstra submission; real multi-file library; web quiz ZIP export and DOM behavior; responsive layouts. '+('component + real HTTP relay' if component else 'direct browser HTTP'))
    finally:browser.close();server.shutdown();server.server_close();thread.join()
