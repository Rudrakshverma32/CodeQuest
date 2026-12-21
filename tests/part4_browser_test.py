"""Part 4 Chromium tests. Uses real HTTP when allowed, otherwise explicit component bridge."""
import sys,tempfile,threading,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import make_server,Store,public_courses,REVISION
from engine.jobs import Coding,public_exercises
from engine.revision import Revision
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
component='--component' in sys.argv
with tempfile.TemporaryDirectory() as t,sync_playwright() as p:
    db=Path(t)/'db';store=Store(db); service=Coding(store); server=make_server(0,db); thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox']); page=browser.new_page(viewport={'width':1366,'height':768});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    try:
        if component:
            reviews=Revision(store,REVISION)
            def bridge(path,body=None):
                if path=="/api/revision":return reviews.change(body)
                if path=='/api/bootstrap':return {'courses':public_courses(),'progress':store.state(),'solutions':{},'coding':public_exercises(),'coding_progress':service.state(),'revision':REVISION,'review_state':reviews.state()}
                raise ValueError(path)
            page.expose_function('bridge',bridge);static=ROOT/'static';html=(static/'index.html').read_text(encoding='utf-8').replace('<link rel="icon" href="/favicon.svg">','').replace('<link rel="stylesheet" href="/styles.css">','<style>'+(static/'styles.css').read_text(encoding='utf-8')+'</style>').replace('<script src="/app.js" defer></script>','');page.set_content(html)
            page.evaluate("""() => {const v={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>v[k]??null,setItem:(k,x)=>v[k]=x}});window.fetch=async(path,o)=>({ok:true,json:async()=>window.bridge(path,o?.body?JSON.parse(o.body):null)})}""")
            page.evaluate('(() => {'+(static/'app.js').read_text(encoding='utf-8')+';window.testFrames=algorithmFrames})()')
        else:page.goto(f'http://127.0.0.1:{server.server_port}',timeout=8000);page.evaluate('window.testFrames=algorithmFrames')
        expect(page.get_by_role('heading',name='Every great quest starts with code.')).to_be_visible()
        assert page.evaluate("testFrames('binary',[3,1,2],2).at(-1).found") == 1
        assert page.evaluate("testFrames('binary',[3,1,2],9).at(-1).found") == -1
        for alg in ('bubble','insertion'):
            for arr in ([3,1,2,1],[-4,0,-8],[1],[3,2,1]):
                assert page.evaluate('([alg,arr])=>testFrames(alg,arr).at(-1).values',[alg,arr])==sorted(arr)
        assert page.evaluate("testFrames('bfs',[]).at(-1).order")==[0,1,2,3,4,5]
        page.locator('[data-nav=visualizer]').click();expect(page.get_by_role('heading',name='Algorithm visualizer')).to_be_visible();page.get_by_role('button',name='Next step').click();expect(page.locator('#viz-message')).to_contain_text('Compare');page.get_by_role('button',name='Previous step').click();expect(page.locator('#viz-prev')).to_be_disabled()
        page.locator('#viz-array').fill('bad');page.get_by_role('button',name='Build trace').click();expect(page.locator('#viz-error')).to_contain_text('Enter 1–12');page.locator('#viz-array').fill('9,1,4,1');page.locator('#viz-target').fill('4');page.get_by_role('button',name='Build trace').click();expect(page.locator('#viz-error')).to_have_text('')
        page.locator('#viz-speed').select_option('200');page.get_by_role('button',name='Play').click();expect(page.locator('#viz-message')).to_contain_text('Found at sorted index 2',timeout=6000);expect(page.locator('#viz-next')).to_be_disabled();page.get_by_role('button',name='Restart trace').click();expect(page.locator('#viz-prev')).to_be_disabled()
        page.locator('#viz-kind').select_option('bubble');page.get_by_role('button',name='Build trace').click();page.get_by_role('button',name='Play').click();page.get_by_role('button',name='Pause').click();expect(page.get_by_role('button',name='Play')).to_be_visible();page.get_by_role('button',name='Play').click();expect(page.locator('#viz-message')).to_have_text('Array sorted.',timeout=10000)
        page.locator('#viz-kind').select_option('insertion');page.get_by_role('button',name='Build trace').click();page.get_by_role('button',name='Play').click();expect(page.locator('#viz-message')).to_have_text('Array sorted.',timeout=10000)
        page.locator('#viz-kind').select_option('bfs');expect(page.locator('#viz-array')).to_be_disabled();page.get_by_role('button',name='Build trace').click();expect(page.locator('.viz-graph')).to_be_visible();page.get_by_role('button',name='Play').click();expect(page.locator('#viz-message')).to_contain_text('BFS traversal complete',timeout=10000);page.screenshot(path=str(ROOT/'docs/algorithm-visualizer.png'),full_page=True)
        page.get_by_role('button',name='Reset sample').click();expect(page.locator('#viz-kind')).to_have_value('binary')
        page.locator('[data-nav=revision]').click()
        expect(page.get_by_role('heading',name='Revision & quizzes')).to_be_visible()
        good=page.get_by_role('button',name='Good',exact=True)
        expect(good).to_be_disabled()
        page.get_by_role('button',name='Reveal answer').click()
        good.click()
        expect(page.locator('main')).to_contain_text('Saved. Next review on')
        assert Revision(store,REVISION).state()['cards'][REVISION[0]['id']]['reviews']==1
        page.get_by_role('button',name='Next',exact=False).click()
        page.get_by_role('button',name='Previous',exact=False).click()
        page.get_by_role('button',name='Reveal answer').click()
        page.get_by_role('button',name='Again',exact=True).click()
        expect(page.locator('main')).to_contain_text('Saved for another try today')
        page.get_by_role('button',name='Hide answer').click()
        expect(good).to_be_disabled()
        page.locator('#rev-course').select_option('dsa');page.get_by_role('button',name='Assessment',exact=True).click();page.get_by_role('button',name='Random',exact=True).click();expect(page.locator('main')).to_contain_text('Not quite. Correct answer: Ascending');expect(page.locator('main')).to_contain_text('Score: 0/1 answered');page.get_by_role('button',name='Next',exact=False).click();page.get_by_role('button',name='Queue',exact=True).click();expect(page.locator('main')).to_contain_text('Score: 1/2 answered');page.screenshot(path=str(ROOT/'docs/revision.png'),full_page=True);page.get_by_role('button',name='Restart assessment').click();expect(page.locator('main')).to_contain_text('Score: 0/0 answered');page.get_by_role('link',name='Review lesson').click();expect(page.get_by_role('heading',name='Binary search trees')).to_be_visible()
        for width in (360,768,1366,1920):
            page.set_viewport_size({'width':width,'height':800})
            for nav in ('visualizer','revision'):
                page.locator(f'[data-nav={nav}]').click();assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(width,nav)
        assert not errors,errors;print('PASS: pure algorithm cases; visualizer selection, input validation, step, speed, playback/pause, reset, BFS graph; flashcards, mastery, filtering, quiz scoring/restart, lesson link; four viewport widths; no page errors; '+('component bridge only' if component else 'real HTTP'))
    finally:browser.close();server.shutdown();server.server_close();thread.join()
