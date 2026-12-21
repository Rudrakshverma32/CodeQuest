"""Part 13 curriculum, isolated reference verification and HTTP integration."""
import json,sys,tempfile,unittest,threading,urllib.request,time,os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from engine.version import VERSION
from app import COURSES,LESSONS,REVISION,Store,make_server,normalize
from engine.jobs import EXERCISES,Coding
from engine.runner import run
from engine.adventure import Adventure
IDS=json.loads((ROOT/'tests/part13_ids.json').read_text(encoding='utf-8'))
class Part13(unittest.TestCase):
    def test_content(self):
        self.assertEqual(len(IDS),12);self.assertEqual(len(COURSES),28);self.assertEqual(len(LESSONS),1674);self.assertEqual(len(REVISION),1674)
        for i in IDS:
            l,e=LESSONS[i],EXERCISES[i];self.assertEqual(len(l['hints']),4);self.assertEqual(len(e['hints']),4);self.assertEqual(len(e['tests']),3);self.assertTrue(e['solution'] and e['starter']);self.assertTrue(any(r['id']==i for r in REVISION))
    def test_references(self):
        cases=[]
        for i in (os.environ.get('CQ_PART13_IDS','').split() or IDS):
            self.assertIn(i,IDS);l,e=LESSONS[i],EXERCISES[i];lang=e.get('runtime',e['language'])
            cases.extend([(i,'example',lang,l['example'],'',l['output']),(i,'trace',lang,l['snippet'],'',l['answer'])]);cases.extend((i,'coding',lang,e['solution'],t['input'],t['expected']) for t in e['tests'])
        def check(c):return c,run(c[2],c[3],c[4])
        with ThreadPoolExecutor(max_workers=2) as pool:
            for (i,kind,_,code,inp,expected),r in pool.map(check,cases):
                with self.subTest(i=i,kind=kind,inp=inp):
                    self.assertEqual(r['status'],'OK',r);self.assertEqual(normalize(r['stdout']),normalize(expected),r);print(i,kind,'PASS',flush=True)
    def test_xor_submission_and_progress(self):
        with tempfile.TemporaryDirectory() as t:
            store=Store(Path(t)/'db');c=Coding(store);i='dl-xor';j=c.start(i,'submit',EXERCISES[i]['solution'])['job'];end=time.monotonic()+60
            while time.monotonic()<end:
                p=c.poll(j)
                if p['done']:break
                time.sleep(.05)
            self.assertTrue(p['done']);self.assertEqual(p['result']['status'],'Accepted',p);self.assertEqual(c.state()[i]['solved'],1);self.assertEqual(Adventure(store,COURSES).state()['daily_coding'],1)
    def test_http(self):
        with tempfile.TemporaryDirectory() as t:
            s=make_server(0,Path(t)/'db');th=threading.Thread(target=s.serve_forever,daemon=True);th.start();base=f'http://127.0.0.1:{s.server_port}'
            try:
                with urllib.request.urlopen(base+'/api/bootstrap') as r:d=json.load(r)
                self.assertEqual(len(d['courses']),28);self.assertEqual(d['coding']['dl-xor']['runtime'],'science');self.assertNotIn('solution',d['coding']['dl-xor']);self.assertNotIn('tests',d['coding']['dl-xor'])
                with urllib.request.urlopen(base+'/api/health') as r:self.assertEqual(json.load(r)['version'],VERSION)
            finally:s.shutdown();s.server_close();th.join()
if __name__=='__main__':unittest.main(verbosity=2)
