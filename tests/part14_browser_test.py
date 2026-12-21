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
        page.evaluate('location.hash="course/backend-web"');expect(page.get_by_role('heading',name='Backend Web Development foundations',exact=True)).to_be_visible()
        page.screenshot(path=str(ROOT/'docs/part14-backend-course.png'),full_page=True)
        page.evaluate('location.hash="journeys/fullstack"');expect(page.get_by_role('heading',name='HTTP and SQLite backend',exact=False)).to_be_visible()
        page.evaluate('location.hash="article/react-node"');expect(page.get_by_role('heading',name='React and Node.js framework foundations')).to_be_visible()
        with page.expect_download() as dl:page.get_by_role('button',name='Download guide').click()
        assert dl.value.suggested_filename=='codequest-react-node.md'
        page.evaluate('location.hash="workshop"');expect(page.locator('#ws-template')).to_be_visible();page.locator('#ws-new-name').fill('Storefront capstone');page.locator('#ws-template').select_option('storefront');page.get_by_role('button',name='Create project').click();expect(page.get_by_role('heading',name='Storefront capstone',exact=True)).to_be_visible()
        with page.expect_download() as dl:page.get_by_role('button',name='Export ZIP').click()
        from engine.workshop import TEMPLATES
        import zipfile,subprocess,time
        with zipfile.ZipFile(dl.value.path()) as z:
            files={n:z.read(n).decode() for n in z.namelist()};assert files==TEMPLATES['storefront']
        # Run trusted original exported demo in its own temporary directory. No learner code executed.
        from pathlib import Path
        # Path is already imported at module scope.
        shopdir=Path(t)/'shop';shopdir.mkdir()
        for name,source in files.items():(shopdir/name).write_text(source, encoding='utf-8')
        proc=subprocess.Popen([sys.executable,'server.py','--port','0'],cwd=shopdir,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True, encoding='utf-8')
        try:
            line=proc.stdout.readline();shopurl=line.split('http://')[1].split('/')[0];shopurl='http://'+shopurl
            shop=browser.new_page(viewport={'width':1200,'height':850});shoperrors=[];shop.on('pageerror',lambda e:shoperrors.append(str(e)))
            if component:
                def shopbridge(path,options=None):
                    assert path.startswith('/api/')
                    o=options or {};body=o.get('body');req=urllib.request.Request(shopurl+path,data=body.encode() if body is not None else None,headers={'Content-Type':'application/json'})
                    try:
                        with opener.open(req,timeout=5) as r:return {'status':r.status,'text':r.read().decode()}
                    except urllib.error.HTTPError as e:return {'status':e.code,'text':e.read().decode()}
                shop.expose_function('shopbridge',shopbridge)
                shop.set_content(files['index.html'].replace('<link rel="stylesheet" href="/style.css">','<style>'+files['style.css']+'</style>').replace('<script defer src="/shop.js"></script>',''))
                shop.evaluate('() => {window.fetch=async(path,o)=>{const r=await window.shopbridge(path,o||{});return {ok:r.status>=200&&r.status<300,json:async()=>JSON.parse(r.text)}}}')
                shop.add_script_tag(content=files['shop.js'])
            else:shop.goto(shopurl)
            expect(shop.locator('#status')).to_have_text('Catalog refreshed.')
            expect(shop.locator('#checkout')).to_be_disabled()
            shop.get_by_role('button',name='Add Notebook').click();shop.get_by_role('button',name='Add Notebook').click();shop.get_by_role('button',name='Add Pen set').click();expect(shop.locator('#total')).to_have_text('₹300')
            shop.get_by_role('button',name='Remove one Notebook').click();expect(shop.locator('#total')).to_have_text('₹180')
            shop.get_by_role('button',name='Place demo order').click();expect(shop.locator('#status')).to_contain_text('Demo order #1 placed');expect(shop.locator('#orders')).to_contain_text('₹180');expect(shop.locator('#checkout')).to_be_disabled();expect(shop.locator('#products')).to_contain_text('7 available')
            shop.screenshot(path=str(ROOT/'docs/part14-storefront.png'),full_page=True)
            for width in (360,768,1366,1920):
                shop.set_viewport_size({'width':width,'height':800});assert shop.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
            shop.get_by_role('button',name='Refresh catalog').click();expect(shop.locator('#status')).to_have_text('Catalog refreshed.');expect(shop.locator('#orders')).to_contain_text('Order #1')
            assert not shoperrors,shoperrors
        finally:proc.terminate();proc.wait(timeout=5)
        assert not errors,errors
        print('PASS: backend course, full-stack roadmap, guide download, Workshop export, real storefront API checkout, cart, orders, refresh and responsive UI. '+('component + real HTTP relay' if component else 'direct browser HTTP'))
    finally:browser.close();server.shutdown();server.server_close();thread.join()
