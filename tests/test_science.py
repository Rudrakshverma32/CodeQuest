"""Part 10 tests. Scientific runtime requires configured packages; missing packages fail closed."""
import json, os, sys, tempfile, unittest, time, threading, urllib.request
from pathlib import Path
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app import COURSES, LESSONS, Store, make_server
from engine.jobs import Coding, EXERCISES, normalize
from engine.runner import run, science_packages
IDS=[i for i in LESSONS if i.startswith(('ds-','ml-'))]
class ScienceTests(unittest.TestCase):
    def test_new_content(self):
        self.assertEqual(len(IDS),104);self.assertEqual(len(COURSES),28)
        for i in IDS:
            e=EXERCISES[i];self.assertEqual(len(e['hints']),4);self.assertGreaterEqual(len(e['tests']),3)
            if e.get('dataset'):self.assertEqual((ROOT/'static/datasets'/e['dataset']).read_text(encoding='utf-8'),e['tests'][0]['input'])
    def test_missing_packages_fail_closed(self):
        with patch.dict(os.environ,{'CQ_SCIENCE_PACKAGES':'/nonexistent/cq-science'}):
            self.assertIsNone(science_packages());self.assertEqual(run('science','print(1)')['status'],'Unavailable');self.assertEqual(run('python','print(1)')['stdout'],'1\n')
    def test_isolation_and_png(self):
        code='''import os,socket,io
import matplotlib.pyplot as plt
for path in ['/etc/passwd','/proc/1/environ','/science/numpy/cq-write-probe']:
    try:
        if path.endswith('probe'): open(path,'w').close()
        else: open(path).read()
        print('BAD')
    except OSError: print('blocked')
try: socket.socket(); print('BAD')
except OSError: print('blocked')
try: os.fork(); print('BAD')
except OSError: print('blocked')
b=io.BytesIO(); plt.plot([1,2],[3,4]); plt.savefig(b,format='png'); print(b.getvalue().startswith(bytes([137,80,78,71,13,10,26,10])))'''
        r=run('science',code);self.assertEqual(r['status'],'OK',r);self.assertEqual(r['stdout'].splitlines(),['blocked']*5+['True'])
    def test_new_references_in_isolation(self):
        cases=[]
        for i in IDS:
            e=EXERCISES[i];l=LESSONS[i];lang=e.get('runtime',e['language'])
            cases.extend([(i,'example',lang,l['example'],'',l['output']),(i,'trace',lang,l['snippet'],'',l['answer'])]);cases.extend((i,'coding',lang,e['solution'],t['input'],t['expected']) for t in e['tests'])
        def check(c):
            i,kind,lang,code,inp,expected=c;return c,run(lang,code,inp)
        with ThreadPoolExecutor(max_workers=1) as pool:
            for (i,kind,lang,_,inp,expected),r in pool.map(check,cases):
                with self.subTest(i=i,kind=kind,inp=inp):
                    self.assertEqual(r['status'],'OK',r);self.assertEqual(normalize(r['stdout']),normalize(expected));print(i,kind,'PASS',flush=True)
    def test_real_coding_submission(self):
        with tempfile.TemporaryDirectory() as t:
            c=Coding(Store(Path(t)/'db'));i='ds-arrays';j=c.start(i,'submit',EXERCISES[i]['solution'])['job'];end=time.monotonic()+60
            while time.monotonic()<end:
                p=c.poll(j)
                if p['done']:break
                time.sleep(.1)
            self.assertTrue(p['done']);self.assertEqual(p['result']['status'],'Accepted',p);self.assertEqual(c.state()[i]['solved'],1)
    def test_http_datasets(self):
        with tempfile.TemporaryDirectory() as t:
            s=make_server(0,Path(t)/'db');th=threading.Thread(target=s.serve_forever,daemon=True);th.start();base=f'http://127.0.0.1:{s.server_port}'
            try:
                for f in ('sales.csv','study-hours.csv'):
                    with urllib.request.urlopen(base+'/datasets/'+f) as r:self.assertEqual(r.read(),(ROOT/'static/datasets'/f).read_bytes())
                with urllib.request.urlopen(base+'/api/bootstrap') as r:
                    d=json.load(r);self.assertEqual(len(d['courses']),28);self.assertEqual(d['coding']['ds-arrays']['runtime'],'science');self.assertNotIn('solution',d['coding']['ds-arrays'])
            finally:s.shutdown();s.server_close();th.join()
if __name__=='__main__':unittest.main(verbosity=2)
