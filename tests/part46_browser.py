import sys,threading,tempfile,shutil,json
from urllib.request import urlopen
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import COURSES,LESSONS,Store,make_server
from engine.jobs import Coding
from engine.workshop import TEMPLATES
with tempfile.TemporaryDirectory() as t,sync_playwright() as p:
 db=Path(t)/'test.db'
 st=Store(db); coding=Coding(st)
 for c in COURSES:
  i=c["lessons"][0]["id"]
  st.action(i,'notes','kept '+i)
 with st.connect() as conn:
  conn.execute("INSERT INTO progress(lesson,solved,revealed) VALUES('net-subnet',1,1)")
  conn.execute("INSERT INTO coding(lesson,solved) VALUES('coa-cpi',1)")
  conn.execute("INSERT INTO adventure_events VALUES('theory','coa-cache','2026-01-01')")
 server=make_server(0,db)
 thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
 url='http://127.0.0.1:'+str(server.server_port)
 def get(endpoint):
  with urlopen(url+'/api/'+endpoint) as r:return json.load(r)
 data=get('bootstrap')
 assert len(data['progress'])==28 and all(v['notes']=='kept '+k for k,v in data['progress'].items())
 assert not data['coding_progress'] and not data['solutions']
 assert len(data['revision'])==len(data['coding'])==len(LESSONS)==1674
 assert set(data['coding'])==set(LESSONS)=={x['id'] for x in data['revision']}
 info=get('adventure')
 assert len(info['regions'])==28 and info['xp']==0 and all(b['id'] in LESSONS for b in info['bosses'])
 with st.connect() as conn:assert conn.execute("SELECT solved FROM progress WHERE lesson='net-subnet'").fetchone()[0]==1
 print('PASS progress retained for 28 courses and archived entries excluded',flush=True)
 browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-gpu','--disable-dev-shm-usage'])
 page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 try:
  page.goto(url)
  expect(page.locator('main h1')).to_be_visible()
  def go(route):
   page.evaluate("route=>{location.hash=route;render()}",route)
   assert not errors,errors
  for width,height in [(360,800),(768,1024),(1366,768),(1920,1080)]:
   page.set_viewport_size(dict(width=width,height=height))
   go('course/applied-ai')
   page.locator('main a[href="#article/ai-mastery-guide"]').first.click()
   page.locator('#aiStep').click()
   expect(page.locator('#aiTotals')).to_contain_text('Step 1 / 3')
   page.locator('#aiAll').click()
   expect(page.locator('#aiLists')).to_contain_text('CHECK_SIZE A 2')
   for batch,expected in [('track ORDER','TRACK_ORDER C 2'),('return policy refund','READ_POLICY B 3'),('size size','REVIEW'),('fit chart return policy','REVIEW'),('123 !!!','REVIEW')]:
    page.locator('#aiBatch').fill(batch)
    page.locator('#aiAll').click()
    expect(page.locator('#aiLists')).to_contain_text(expected)
   page.locator('#aiReset').click()
   expect(page.locator('#aiLog li')).to_have_count(0)
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
   for route in ['article/ai-challenges','article/ai-projects','lesson/ai-studio','code/ai-studio']:
    go(route)
    assert 'Page not found' not in page.locator('main').inner_text()
   print('PASS Applied AI UI',width,flush=True)
  from engine.jobs import EXERCISES
  btn=page.locator('[data-lab="submit"]')
  expect(btn).to_be_enabled(timeout=90000)
  page.locator('#source-code').fill(EXERCISES['ai-studio']['solution'])
  btn.click()
  expect(page.locator('main')).to_contain_text('Accepted',timeout=360000)
  print('PASS Applied AI submit',flush=True)
  go('learn')
  expect(page.locator('main a.card')).to_have_count(28)
  expect(page.locator('main')).to_contain_text('All 28 courses')
  for course in COURSES:
   go('article/'+course['mastery_guide'])
   assert 'Page not found' not in page.locator('main').inner_text(),course['id']
   go('course/'+course['id'])
   first=course['lessons'][0]
   go('lesson/'+first['id'])
   expect(page.locator('main h1')).to_have_text(first['title'])
  assert page.evaluate('JOURNEYS.every(j=>j.stages.every(s=>s[1].every(id=>!!coding[id])))&&ELITE_ARTICLES.every(a=>!!coding[a.link])')
  for route in ['journeys/fullstack','journeys/cse','article/systems-interview','visualizer','web','revision','workshop']:
   go(route)
   assert 'Page not found' not in page.locator('main').inner_text()
  expect(page.locator('#ws-template option')).to_have_count(len(TEMPLATES))
  for route in ('course/networks','lesson/net-tcp','code/net-delay','course/coa','lesson/coa-cache','code/coa-studio','article/coa-mastery-guide'):
   go(route)
   expect(page.locator('main h1')).to_have_text('Page not found')
  assert not errors,errors
  print('PASS all first lessons, journey and article links, Web Studio, visualizer, revision, Workshop and removed routes')
 finally:
  browser.close();server.shutdown();server.server_close()
