"""Actual Chromium rendering, with local service bridge if HTTP unavailable."""
import sys,tempfile,threading,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import make_server,Store,public_courses,REVISION
from engine.jobs import Coding,public_exercises,EXERCISES
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
component='--component' in sys.argv
with tempfile.TemporaryDirectory() as t,sync_playwright() as p:
    db=Path(t)/'db';store=Store(db); service=Coding(store); server=make_server(0,db);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();url=f'http://127.0.0.1:{server.server_port}'
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1366,'height':768},accept_downloads=True);errors=[];external=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http://','https://')) and not r.url.startswith(url+'/') else None)
    try:
        if component:
            def bridge(path,body=None):
                if path=='/api/bootstrap':return {'courses':public_courses(),'progress':store.state(),'solutions':{},'coding':public_exercises(),'coding_progress':service.state(),'revision':REVISION}
                if path=='/api/runtime':return service.readiness()
                if path=='/api/code/action':return service.change(body['lesson'],body['action'],body.get('code'))
                if path=='/api/code/start':return service.start(body['lesson'],body['mode'],body['code'],body.get('input',''))
                if path in ('/api/code/poll','/api/code/stop'):return service.poll(body['job'],path.endswith('stop'))
                raise ValueError(path)
            page.expose_function('bridge',bridge);static=ROOT/'static';html=(static/'index.html').read_text(encoding='utf-8').replace('<link rel="icon" href="/favicon.svg">','').replace('<link rel="stylesheet" href="/styles.css">','<style>'+(static/'styles.css').read_text(encoding='utf-8')+'</style>').replace('<script src="/app.js" defer></script>','');page.set_content(html)
            page.evaluate("""() => {const v={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>v[k]??null,setItem:(k,x)=>v[k]=x}});window.fetch=async(path,o)=>({ok:true,json:async()=>window.bridge(path,o?.body?JSON.parse(o.body):null)})}""")
            page.evaluate('(() => {'+(static/'app.js').read_text(encoding='utf-8')+'})()')
        else:page.goto(url,timeout=8000)
        expect(page.get_by_role('heading',name='Every great quest starts with code.')).to_be_visible()
        page.locator('[data-nav=learn]').click();expect(page.locator('a.card')).to_have_count(19)
        page.screenshot(path=str(ROOT/'docs/part5-courses.png'),full_page=True)
        for i in ('java-arithmetic','js-arrays','sql-group','html-list','css-box'):
            page.evaluate('(id)=>location.hash="code/"+id',i);expect(page.locator('#runtime-status')).to_contain_text('available',timeout=25000)
            page.locator('#source-code').fill(EXERCISES[i]['solution']);page.get_by_role('button',name='Submit code').click();expect(page.locator('#run-status')).to_have_text('Accepted',timeout=45000)
            page.get_by_role('button',name='Reveal coding hint').click();expect(page.get_by_role('heading',name='Hints (1/4)')).to_be_visible()
            with page.expect_download() as dl:page.get_by_role('button',name='Download code').click()
            assert dl.value.suggested_filename==('Main.java' if i.startswith('java') else 'main.'+{'js':'js','sql':'sql','html':'html','css':'css'}[i.split('-')[0]])
        page.locator('[data-nav=web]').click();expect(page.get_by_role('heading',name='Web Studio')).to_be_visible();frame=page.frame_locator('#web-frame');expect(frame.get_by_role('heading',name='My learning quest')).to_be_visible()
        page.locator('#web-html').fill('<h1 class="test" onclick="alert(1)">Hello preview</h1><script>parent.document.body.innerHTML="BAD"</script><img src="https://example.com/remote.png"><iframe src="https://example.com"></iframe><a href="https://example.com">Link</a>');page.locator('#web-css').fill('.test { color: rgb(10, 20, 30); }');page.get_by_role('button',name='Update preview').click();expect(frame.get_by_role('heading',name='Hello preview')).to_have_css('color','rgb(10, 20, 30)');expect(page.locator('#web-status')).to_contain_text('unsupported element');assert frame.locator('script,img,iframe,a,[onclick]').count()==0
        page.locator('#web-css').fill('p {background: url(https://example.com/x)}');page.get_by_role('button',name='Update preview').click();expect(page.locator('#web-status')).to_contain_text('Unsupported CSS');page.locator('#web-css').fill('.test { color: red; }');page.get_by_role('button',name='Update preview').click();expect(frame.get_by_role('heading',name='Hello preview')).to_have_css('color','rgb(255, 0, 0)');page.get_by_role('button',name='Save draft').click();expect(page.locator('#toast')).to_contain_text('saved');assert 'Hello preview' in page.evaluate("localStorage.getItem('cq-web-draft')")
        with page.expect_download() as dl:page.get_by_role('button',name='Download HTML').click()
        assert dl.value.suggested_filename=='codequest-page.html'; doc=Path(dl.value.path()).read_text(encoding='utf-8');assert '<script>' not in doc and 'example.com' not in doc and 'Hello preview' in doc
        page.once('dialog',lambda d:d.accept());page.get_by_role('button',name='Reset sample').click();expect(frame.get_by_role('heading',name='My learning quest')).to_be_visible();page.screenshot(path=str(ROOT/'docs/web-studio.png'),full_page=True)
        for width in (360,768,1366,1920):
            page.set_viewport_size({'width':width,'height':800});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
        page.get_by_role('link',name='HTML lessons').click();expect(page.get_by_role('heading',name='HTML foundations')).to_be_visible();page.locator('[data-nav=web]').click();page.get_by_role('link',name='CSS lessons').click();expect(page.get_by_role('heading',name='CSS foundations')).to_be_visible()
        assert not errors,errors;assert not external,external; print('PASS: five subject submissions, hints/downloads, Web Studio rendering and CSS, active content omission, external request check, blocked URL CSS, save/export/reset, navigation, four viewport widths, no page errors; '+('component bridge' if component else 'real HTTP'))
    finally:browser.close();server.shutdown();server.server_close();thread.join()
