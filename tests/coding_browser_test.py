"""Standalone Chromium UI test with real coding service bridge (not HTTP E2E)."""
import sys,tempfile,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import Store,public_courses,LESSONS
from engine.jobs import Coding,public_exercises
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as p:
    service=Coding(Store(Path(tmp)/'db')); browser=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox']); page=browser.new_page(viewport={'width':1366,'height':768},accept_downloads=True); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    def bridge(path,body=None):
        if path=='/api/bootstrap': return {'courses':public_courses(),'progress':{},'solutions':{},'coding':public_exercises(),'coding_progress':service.state()}
        if path=='/api/runtime': return service.readiness()
        if path=='/api/code/action': return service.change(body['lesson'],body['action'],body.get('code'))
        if path=='/api/code/start': return service.start(body['lesson'],body['mode'],body['code'],body.get('input',''))
        if path in ('/api/code/poll','/api/code/stop'): return service.poll(body['job'],path.endswith('stop'))
        raise ValueError(path)
    page.expose_function('bridge',bridge); static=ROOT/'static'; html=(static/'index.html').read_text(encoding='utf-8').replace('<link rel="icon" href="/favicon.svg">','').replace('<link rel="stylesheet" href="/styles.css">','<style>'+(static/'styles.css').read_text(encoding='utf-8')+'</style>').replace('<script src="/app.js" defer></script>',''); page.set_content(html)
    page.evaluate("""() => {const v={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>v[k]??null,setItem:(k,x)=>v[k]=x}});window.fetch=async(path,o)=>({ok:true,json:async()=>window.bridge(path,o?.body?JSON.parse(o.body):null)})}""")
    page.evaluate('(() => {'+(static/'app.js').read_text(encoding='utf-8')+'})()')
    page.locator('[data-nav=lab]').click(); expect(page.locator('.lesson-row')).to_have_count(len(public_exercises())); page.get_by_role('link',name='Add two numbers').click(); expect(page.locator('#runtime-status')).to_contain_text('available',timeout=45000)
    code=page.locator('#source-code'); code.fill('print(sum(int(input()) for _ in range(2)))'); page.locator('#custom-input').fill('11\n22\n'); page.get_by_role('button',name='Run code').click(); expect(page.locator('#run-output')).to_contain_text('33',timeout=20000)
    page.get_by_role('button',name='Clear console').click(); expect(page.locator('#run-output')).to_contain_text('Console cleared'); page.get_by_role('button',name='Save code').click(); expect(page.locator('#toast')).to_contain_text('Code saved locally')
    for n in range(1,5):
        page.get_by_role('button',name='Reveal coding hint').click(); expect(page.get_by_role('heading',name=f'Hints ({n}/4)')).to_be_visible()
    expect(page.get_by_role('button',name='All coding hints shown')).to_be_disabled()
    page.once('dialog',lambda d:d.dismiss()); page.get_by_role('button',name='View coding solution').click(); expect(page.get_by_role('button',name='View coding solution')).to_be_enabled()
    page.once('dialog',lambda d:d.accept()); page.get_by_role('button',name='View coding solution').click(); expect(page.get_by_role('heading',name='Reference solution')).to_be_visible()
    page.get_by_role('button',name='Submit code').click(); expect(page.locator('#run-status')).to_have_text('Accepted',timeout=30000); expect(page.locator('#top-xp')).to_have_text('25 XP')
    page.screenshot(path=str(ROOT/'docs/coding-lab.png'),full_page=True)
    with page.expect_download() as dl: page.get_by_role('button',name='Download code').click()
    assert dl.value.suggested_filename=='main.py'
    page.once('dialog',lambda d:d.accept()); page.get_by_role('button',name='Reset code').click(); expect(code).to_contain_text('') if False else None; assert '# Print the sum' in code.input_value()
    code.fill('while True: pass'); page.get_by_role('button',name='Run code').click(); expect(page.get_by_role('button',name='Stop execution')).to_be_enabled(); page.get_by_role('button',name='Stop execution').click(); expect(page.locator('#run-status')).to_have_text('Cancelled',timeout=45000)
    for width,height in [(360,800),(768,1024),(1366,768),(1920,1080)]:
        page.set_viewport_size({'width':width,'height':height}); assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
    page.locator('[data-nav=projects]').click(); expect(page.get_by_role('heading',name='Project library')).to_be_visible(); expect(page.locator('article.card')).to_have_count(sum(bool(l.get("project")) for l in LESSONS.values()))
    page.locator('article.card').filter(has=page.get_by_role('heading',name='Mini-project: expense tracker')).get_by_role('link',name='Read project brief').click(); expect(page.get_by_role('heading',name='Milestones')).to_be_visible(); expect(page.get_by_role('heading',name='Extension ideas')).to_be_visible()
    page.get_by_role('link',name='Open coding lab').click(); expect(page.get_by_role('heading',name='Expense report')).to_be_visible(); expect(page.locator('#runtime-status')).to_contain_text('available',timeout=45000)
    page.locator('#source-code').fill('a=list(map(int,input().split()))\nprint(sum(a),max(a,default=0))'); page.get_by_role('button',name='Submit code').click(); expect(page.locator('#run-status')).to_have_text('Accepted',timeout=30000)
    page.locator('[data-nav=projects]').click(); expect(page.locator('article.card').filter(has=page.get_by_role('heading',name='Mini-project: expense tracker'))).to_contain_text('Solved'); page.screenshot(path=str(ROOT/'docs/projects.png'),full_page=True)
    page.locator('[data-nav=learn]').click(); page.locator('a.card').filter(has=page.get_by_role('heading',name='Data Structures & Algorithms')).click(); expect(page.get_by_role('heading',name='Chapter 2 · Searching & sorting')).to_be_visible(); page.screenshot(path=str(ROOT/'docs/dsa-course.png'),full_page=True)
    page.locator('a[href="#lesson/dsa-binary"]').click(); expect(page.get_by_role('heading',name='Binary search')).to_be_visible(); expect(page.get_by_role('heading',name='Learn the concept')).to_be_visible(); page.get_by_role('link',name='Open coding lab').click(); expect(page.get_by_role('heading',name='Find in sorted array')).to_be_visible(); expect(page.locator('#runtime-status')).to_contain_text('available',timeout=45000)
    for width in [360,768,1366,1920]:
        page.set_viewport_size({'width':width,'height':800}); assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
    assert not errors,errors; browser.close(); print('PASS: all lab routes listed; actual runtime bridge, input/output, submit, hints, solution, save, reset, download, clear, stop, XP, project navigation and accepted solution, DSA chapter routing, four viewport widths; no JS exceptions. HTTP/browser storage not tested.')
