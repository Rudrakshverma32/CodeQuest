"""Optional browser QA; requires playwright and a locally installed Chromium."""
import os, sys, tempfile, threading, shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import make_server, Store, public_courses, LESSONS
from playwright.sync_api import sync_playwright, expect

def run(component=False):
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'browser.db'; server=make_server(0,db); thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start(); url=f'http://127.0.0.1:{server.server_port}'
        errors=[]; external=[]
        try:
            with sync_playwright() as p:
                executable=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('google-chrome')
                browser=p.chromium.launch(executable_path=executable,headless=True,args=['--no-sandbox'] if sys.platform.startswith('linux') else [])
                context=browser.new_context(viewport={'width':1366,'height':768}); page=context.new_page()
                page.on('pageerror',lambda e:errors.append(str(e)))
                def route(r):
                    if not r.request.url.startswith(url+'/'): external.append(r.request.url); r.abort()
                    else: r.continue_()
                context.route('**/*',route)
                if component:
                    # Standalone DOM test. No localhost navigation, no HTTP transport, no real browser storage.
                    store=Store(db)
                    def bridge(path,body=None):
                        if path=='/api/bootstrap':
                            state=store.state(); return {'courses':public_courses(),'progress':state,'solutions':{i:{'answer':LESSONS[i]['answer'],'explanation':LESSONS[i]['solution']} for i,p in state.items() if p['revealed']}}
                        return store.action(body['lesson'],body['action'],body.get('value'))
                    page.expose_function('componentBridge',bridge)
                    root=Path(__file__).resolve().parents[1]/'static'
                    html=(root/'index.html').read_text(encoding='utf-8').replace('<link rel="icon" href="/favicon.svg">','').replace('<link rel="stylesheet" href="/styles.css">','<style>'+(root/'styles.css').read_text(encoding='utf-8')+'</style>').replace('<script src="/app.js" defer></script>','')
                    page.set_content(html)
                    page.evaluate("""() => { const values={}; Object.defineProperty(window,'localStorage',{value:{getItem:k=>values[k]??null,setItem:(k,v)=>values[k]=v}}); window.fetch=async (path,options)=>({ok:true,json:async()=>window.componentBridge(path,options?.body?JSON.parse(options.body):null)}); }""")
                    page.evaluate('(() => {'+(root/'app.js').read_text(encoding='utf-8')+'})()')
                else: page.goto(url)
                expect(page.get_by_role('heading',name='Every great quest starts with code.')).to_be_visible()
                page.screenshot(path=str(Path(__file__).resolve().parents[1]/'docs/dashboard.png'),full_page=True)
                page.get_by_role('link',name='Continue learning').click(); expect(page.get_by_role('heading',name='Hello, world!')).to_be_visible()
                page.locator('#answer').fill('wrong'); page.get_by_role('button',name='Check answer').click(); expect(page.locator('#feedback')).to_contain_text('Not quite')
                page.locator('#answer').fill('CodeQuest\nLevel 1'); page.get_by_role('button',name='Save answer').click(); expect(page.locator('#toast')).to_contain_text('Saved locally')
                for i in range(1,5):
                    page.get_by_role('button',name='Reveal next hint').click(); expect(page.get_by_role('heading',name=f'Hints ({i}/4)')).to_be_visible()
                expect(page.get_by_role('button',name='All hints shown')).to_be_disabled()
                page.once('dialog',lambda d:d.dismiss()); page.get_by_role('button',name='View solution').click(); expect(page.get_by_role('button',name='View solution')).to_be_enabled()
                page.once('dialog',lambda d:d.accept()); page.get_by_role('button',name='View solution').click(); expect(page.get_by_role('heading',name='Solution',exact=True)).to_be_visible()
                page.locator('#notes').fill('<script>not executable</script>'); page.get_by_role('button',name='Save notes').click(); expect(page.locator('#toast')).to_contain_text('Saved locally')
                page.get_by_role('button',name='Bookmark',exact=False).click(); expect(page.get_by_role('button',name='Bookmarked')).to_be_visible()
                page.get_by_role('button',name='Check answer').click(); expect(page.locator('#feedback')).to_contain_text('Correct!'); expect(page.locator('#top-xp')).to_have_text('25 XP')
                page.get_by_role('button',name='Check answer').click(); expect(page.locator('#feedback')).to_contain_text('Correct!'); expect(page.locator('#top-xp')).to_have_text('25 XP')
                page.evaluate("location.hash='home'") if component else page.reload();
                if component: page.evaluate("location.hash='lesson/py-hello'")
                expect(page.get_by_role('heading',name='Hello, world!')).to_be_visible(); expect(page.locator('#notes')).to_have_value('<script>not executable</script>'); expect(page.locator('#answer')).to_have_value('CodeQuest\nLevel 1'); expect(page.get_by_role('heading',name='Solution',exact=True)).to_be_visible()
                page.screenshot(path=str(Path(__file__).resolve().parents[1]/'docs/lesson.png'),full_page=True)
                page.get_by_role('link',name='Next lesson').click(); expect(page.get_by_role('heading',name='Variables and values')).to_be_visible()
                page.get_by_role('link',name='Previous lesson').click(); expect(page.get_by_role('heading',name='Hello, world!')).to_be_visible()
                page.get_by_role('link',name='Course overview').click(); expect(page.get_by_role('heading',name='Python foundations')).to_be_visible()
                page.locator('[data-nav=learn]').click(); expect(page.get_by_role('heading',name='Explore courses')).to_be_visible(); page.locator('a.card').filter(has=page.get_by_role('heading',name='C',exact=True)).click(); expect(page.get_by_role('heading',name='C foundations')).to_be_visible()
                page.locator('[data-nav=practice]').click(); page.get_by_role('searchbox').fill('variables'); expect(page.locator('#results .lesson-row')).to_have_count(sum('variables' in (l['title']+' '+l['concept']+' '+c['title']).lower() for c in public_courses() for l in c['lessons'])); page.get_by_role('searchbox').fill('not-found'); expect(page.locator('#results')).to_contain_text('No matching'); page.get_by_role('searchbox').fill(''); page.get_by_role('combobox').select_option('solved'); expect(page.locator('#results .lesson-row')).to_have_count(1)
                page.locator('[data-nav=bookmarks]').click(); expect(page.locator('#results .lesson-row')).to_have_count(1); page.locator('#results .lesson-row').click(); page.get_by_role('button',name='Bookmarked').click(); expect(page.get_by_role('button',name='Bookmark',exact=False)).to_have_attribute('aria-pressed','false')
                page.locator('[data-nav=bookmarks]').click(); expect(page.locator('#results')).to_contain_text('No matching')
                page.locator('[data-nav=progress]').click(); expect(page.locator('main')).to_contain_text(f'1/{len(LESSONS)}'); expect(page.locator('main')).to_contain_text('3 attempt(s)')
                page.locator('[data-nav=settings]').click(); page.get_by_role('button',name='Light theme').click(); expect(page.locator('body')).to_have_class('light'); page.evaluate("location.hash='home'") if component else page.reload();
                if component: page.evaluate("location.hash='settings'")
                expect(page.locator('body')).to_have_class('light'); page.get_by_role('button',name='Dark theme').click(); expect(page.locator('body')).not_to_have_class('light')
                for width,height in [(360,800),(768,1024),(1366,768),(1920,1080)]:
                    page.set_viewport_size({'width':width,'height':height}); page.locator('[data-nav=home]').click(); expect(page.get_by_role('heading',name='Every great quest starts with code.')).to_be_visible(); assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),f'home overflow at {width}'
                    page.get_by_role('link',name='Continue learning').click(); expect(page.get_by_role('heading',name='Variables and values')).to_be_visible(); assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),f'lesson overflow at {width}'
                    if width==360: page.screenshot(path=str(Path(__file__).resolve().parents[1]/'docs/mobile.png'),full_page=True)
                page.evaluate("location.hash='missing'") if component else page.goto(url+'/#missing'); expect(page.get_by_role('heading',name='Page not found')).to_be_visible(); page.get_by_role('link',name='Back to dashboard').click(); expect(page.get_by_role('heading',name='Every great quest starts with code.')).to_be_visible()
                assert not errors,errors; assert not external,external
                browser.close()
            print('PASS: Chromium standalone DOM workflows; 4 viewports; no page exceptions; HTTP transport and persistent browser storage not tested in this mode.' if component else 'PASS: Chromium end-to-end workflows; 4 viewports; zero page exceptions; zero external requests.')
        finally: server.shutdown(); server.server_close(); thread.join()
if __name__=='__main__': run('--component' in sys.argv)
