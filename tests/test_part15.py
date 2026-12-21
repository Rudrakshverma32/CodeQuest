"""Verify new lessons using real isolated runs, and systems lab capstone."""
import json,sys,tempfile,unittest,subprocess,threading,urllib.request,time,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from engine.version import VERSION
from app import COURSES,LESSONS,REVISION,Store,make_server,normalize
from engine.jobs import EXERCISES,Coding
from engine.runner import run
from engine.workshop import TEMPLATES,validate_files
IDS=json.loads((ROOT/'tests/part15_ids.json').read_text(encoding='utf-8'))
class Part15(unittest.TestCase):
    def test_content(self):
        self.assertEqual(len(IDS),11);self.assertEqual(len(COURSES),28);self.assertEqual(len(LESSONS),1674);self.assertEqual(len(REVISION),1674)
        for i in IDS:
            l,e=LESSONS[i],EXERCISES[i];self.assertEqual(len(l['hints']),4);self.assertEqual(len(e['hints']),4);self.assertTrue(e['tests'] and e['solution']);self.assertTrue(any(r['id']==i for r in REVISION))
    def test_references(self):
        cases=[]
        for i in (os.environ.get('CQ_PART15_IDS','').split() or IDS):
            self.assertIn(i,IDS);l,e=LESSONS[i],EXERCISES[i];lang=e['language']
            cases.extend([(i,'example',lang,l['example'],'',l['output']),(i,'trace',lang,l['snippet'],'',l['answer'])]);cases.extend((i,'coding',lang,e['solution'],t['input'],t['expected']) for t in e['tests'])
        def check(c):return c,run(c[2],c[3],c[4])
        with ThreadPoolExecutor(max_workers=2) as pool:
            for (i,kind,_,code,inp,expected),r in pool.map(check,cases):
                with self.subTest(i=i,kind=kind,inp=inp):
                    self.assertEqual(r['status'],'OK',r);self.assertEqual(normalize(r['stdout']),normalize(expected),r);print(i,kind,'PASS',flush=True)
    def test_systems_capstone(self):
        files=TEMPLATES['systems'];validate_files(files)
        for inp,out in [('fcfs\n3 2 4','Waiting: 0 3 5'),('fifo\n3\n1 2 3 1 4 2','Faults: 4')]:
            r=run('python','',inp,files=files,entry='main.py');self.assertEqual(r['status'],'OK',r);self.assertEqual(normalize(r['stdout']),out)
        with tempfile.TemporaryDirectory() as t:
            for name,source in files.items():(Path(t)/name).write_text(source, encoding='utf-8')
            r=subprocess.run([sys.executable,'-m','unittest','-v','test_simulator'],cwd=t,capture_output=True,text=True,timeout=30, encoding='utf-8');print(r.stdout+r.stderr);self.assertEqual(r.returncode,0)
    def test_submission_and_http(self):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'db';s=make_server(0,path);th=threading.Thread(target=s.serve_forever,daemon=True);th.start();base=f'http://127.0.0.1:{s.server_port}'
            try:
                def req(path,p=None):
                    r=urllib.request.Request(base+path,data=json.dumps(p).encode() if p is not None else None,headers={'Content-Type':'application/json'});return json.load(urllib.request.urlopen(r,timeout=30))
                self.assertEqual(req('/api/health')['version'],VERSION);d=req('/api/bootstrap');self.assertEqual(len(d['courses']),28);self.assertNotIn('tests',d['coding']['os-fcfs']);self.assertNotIn('solution',d['coding']['os-fcfs'])
                j=req('/api/code/start',{'lesson':'os-fcfs','mode':'submit','code':EXERCISES['os-fcfs']['solution']})['job'];end=time.monotonic()+60
                while time.monotonic()<end:
                    p=req('/api/code/poll',{'job':j})
                    if p['done']:break
                    time.sleep(.05)
                self.assertTrue(p['done']);self.assertEqual(p['result']['status'],'Accepted');self.assertEqual(req('/api/bootstrap')['coding_progress']['os-fcfs']['solved'],1)
            finally:s.shutdown();s.server_close();th.join()
if __name__=='__main__':unittest.main(verbosity=2)
