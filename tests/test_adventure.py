import unittest,tempfile,time,threading,json,urllib.request,urllib.error
from datetime import date,timedelta
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import Store,COURSES,LESSONS,make_server
from engine.adventure import Adventure,record_completion,BOSSES
from engine.jobs import Coding,EXERCISES
class AdventureTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/'db';self.store=Store(self.path);self.coding=Coding(self.store);self.a=Adventure(self.store,COURSES)
    def tearDown(self):self.tmp.cleanup()
    def test_first_completion_and_persistence(self):
        i='py-vars';self.store.action(i,'submit','wrong');self.store.action(i,'hint');self.assertEqual(self.a.state()['daily'],0)
        self.store.action(i,'submit',LESSONS[i]['answer']);self.store.action(i,'submit',LESSONS[i]['answer']);d=self.a.state();self.assertEqual((d['daily'],d['xp'],d['streak']),(1,25,1))
        self.assertEqual(Adventure(Store(self.path),COURSES).state()['daily'],1)
    def test_coding_accepted_and_run_no_credit(self):
        i='py-hello';ex=EXERCISES[i]
        def wait(mode,code):
            job=self.coding.start(i,mode,code)['job'];limit=time.monotonic()+30
            while time.monotonic()<limit:
                p=self.coding.poll(job)
                if p['done']:return p['result']['status']
                time.sleep(.03)
            self.fail('timeout')
        self.assertEqual(wait('run',ex['solution']),'OK');self.assertEqual(self.a.state()['daily'],0)
        self.assertEqual(wait('submit','print("wrong")'),'Wrong Answer');self.assertEqual(self.a.state()['daily'],0)
        for _ in range(2):self.assertEqual(wait('submit',ex['solution']),'Accepted')
        d=self.a.state();self.assertEqual((d['daily'],d['daily_coding'],d['xp']),(1,1,25))
    def test_calendar_and_week_boundaries(self):
        today=date(2026,12,14);a=Adventure(self.store,COURSES,lambda:today)
        with self.store.connect() as db:
            for i,offset in zip(['py-hello','py-vars','py-if','py-loop','py-functions'],[0,1,2,5,-1]):record_completion(db,'theory',i,today-timedelta(days=offset))
        d=a.state();self.assertEqual((d['daily'],d['weekly'],d['streak'],d['best_streak']),(1,1,3,3));self.assertEqual(len(d['calendar']),14)
        tomorrow=Adventure(self.store,COURSES,lambda:today+timedelta(days=2));self.assertEqual(tomorrow.state()['streak'],4)
        later=Adventure(self.store,COURSES,lambda:today+timedelta(days=3));self.assertEqual(later.state()['streak'],0)
    def test_goal_and_locked_skins(self):
        for v in [0,11,True,1.5,'3']:
            with self.assertRaises(ValueError):self.a.change({'action':'goal','value':v})
        self.assertEqual(self.a.change({'action':'goal','value':5})['profile']['goal'],5)
        with self.assertRaises(ValueError):self.a.change({'action':'skin','value':'gold'})
        for i in ['py-hello','py-vars','py-if','py-loop']:self.store.action(i,'submit',LESSONS[i]['answer'])
        self.assertEqual(self.a.change({'action':'skin','value':'gold'})['profile']['skin'],'gold')
        self.assertEqual(Adventure(Store(self.path),COURSES).state()['profile'],{'goal':5,'skin':'gold'})
    def test_migration_and_boss_mastery(self):
        # Legacy solved rows remain lifetime credit, no invented activity dates.
        ids=[l['id'] for c in COURSES if c['id']=='html' for l in c['lessons']]
        with self.store.connect() as db:
            for i in ids:
                db.execute('INSERT INTO progress(lesson,solved) VALUES (?,1)',(i,));db.execute('INSERT INTO coding(lesson,solved) VALUES (?,1)',(i,))
        d=self.a.state();self.assertEqual((d['daily'],d['xp']),(0,50*len(ids)));self.assertTrue(next(r for r in d['regions'] if r['id']=='html')['mastered']);self.assertTrue(all(c['mastered'] for c in next(r for r in d['regions'] if r['id']=='html')['chapters']));self.assertTrue(next(b for b in d['bosses'] if b['id']=='html-list')['defeated']);self.assertTrue(all(i in EXERCISES for i,_ in BOSSES));self.store.action(ids[0],'submit',LESSONS[ids[0]]['answer']);self.assertEqual(self.a.state()['daily'],0)
    def test_http(self):
        s=make_server(0,self.path);t=threading.Thread(target=s.serve_forever,daemon=True);t.start();url=f'http://127.0.0.1:{s.server_port}'
        def get(path,body=None):return json.load(urllib.request.urlopen(urllib.request.Request(url+path,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'})))
        try:
            self.assertEqual(get('/api/adventure')['daily'],0);self.assertEqual(get('/api/adventure/action',{'action':'goal','value':2})['profile']['goal'],2)
            with self.assertRaises(urllib.error.HTTPError) as err:get('/api/adventure/action',{'action':'skin','value':'ice'})
            self.assertEqual(err.exception.code,400)
        finally:s.shutdown();s.server_close();t.join()
if __name__=='__main__':unittest.main(verbosity=2)
