"""Complete DSA path references, capstone, and progress/judge verification."""
import json,sys,tempfile,unittest,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app import COURSES, LESSONS, REVISION, Store, public_courses
from engine.jobs import EXERCISES, Coding, normalize
from engine.runner import run
from engine.workshop import TEMPLATES, Workshop,pack_zip,unpack_zip
C=next(c for c in COURSES if c['id']=='dsa')
IDS=json.loads((ROOT/'tests/part21_ids.json').read_text(encoding='utf-8'))
def check(item):
    i,kind,lang,code,inp,expected=item
    r=run(lang,code,inp)
    if r['status']!='OK' or normalize(r['stdout'])!=normalize(expected):raise AssertionError((i,kind,inp,expected,r))
    return i,kind
class Part21(unittest.TestCase):
    def test_curriculum(self):
        self.assertEqual(len(C['lessons']),86);self.assertEqual(len(IDS),58)
        self.assertEqual(C['curriculum_status'],'core_path_complete')
        self.assertEqual({c['id'] for c in COURSES if c.get('curriculum_status')=='core_path_complete'},{'c','cpp','python','dsa','java','html','css','javascript','typescript','sql','dbms','backend-web','os','software-engineering','bash','go','rust','csharp','kotlin','php','ruby','lua','dart','r','data-science','machine-learning','deep-learning','applied-ai'})
        self.assertEqual(len(COURSES),28)
        self.assertEqual({l['id'] for l in C['lessons']},{r['id'] for r in REVISION if r['course']=='dsa'})
        self.assertEqual({l['level'] for l in C['lessons']},{'Beginner','Intermediate','Advanced','Expert'})
        for i in IDS:
            self.assertGreaterEqual(len(EXERCISES[i]['tests']),3);self.assertTrue(LESSONS[i]['objectives'])
        self.assertNotIn('answer',next(c for c in public_courses() if c['id']=='dsa')['lessons'][0])
    def test_all_dsa_references(self):
        items=[]
        for l in C['lessons']:
            i=l['id'];e=EXERCISES[i]
            items.extend([(i,'example',l['language'],l['example'],'',l['output']),(i,'trace',l['language'],l['snippet'],'',l['answer'])])
            items.extend((i,'coding',e['language'],e['solution'],t['input'],t['expected']) for t in e['tests'])
        failures=[]
        with ThreadPoolExecutor(max_workers=3) as pool:
            futures=[pool.submit(check,x) for x in items]
            for item,future in zip(items,futures):
                try:print(*future.result(),'PASS',flush=True)
                except Exception as exc:failures.append(str(exc));print('FAIL',exc,flush=True)
        self.assertFalse(failures,'\n'.join(failures));print('TOTAL VERIFIED',len(items),flush=True)
    def test_progress_and_judge(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'db';s=Store(p)
            for i in ('c-hello','cpp-hello','py-hello','dsa-complexity'):self.assertTrue(s.action(i,'submit',LESSONS[i]['answer'])['correct'])
            i='dsa-kmp';s.action(i,'notes','DSA mastery')
            c=Coding(s)
            for code,expected in [('print("0")','Wrong Answer'),(EXERCISES[i]['solution'],'Accepted')]:
                j=c.start(i,'submit',code)['job'];end=time.monotonic()+30
                while time.monotonic()<end:
                    res=c.poll(j)
                    if res['done']:break
                    time.sleep(.05)
                self.assertTrue(res['done']);self.assertEqual(res['result']['status'],expected,res)
            self.assertEqual(Coding(Store(p)).state()[i]['solved'],1)
            for old in ('c-hello','cpp-hello','py-hello','dsa-complexity'):self.assertEqual(Store(p).state()[old]['solved'],1)
            self.assertEqual(Store(p).state()[i]['notes'],'DSA mastery')
    def test_capstone(self):
        files=TEMPLATES['dsa-route-planner'];self.assertEqual(unpack_zip(pack_zip(files)),files)
        cases=[
            ('TEST\nQ\n','PASS'),
            ('N 4\nE 0 2 1\nE 0 1 1\nE 2 3 2\nE 1 3 2\nR 0 3\nD 0\nR 3 0\nQ\n','OK\nOK\nOK\nOK\nOK\n3: 0 1 3\n0 1 1 3\nUNREACHABLE'),
            ('R 0 0\nN 2\nE 0 1 -1\nE 0 2 4\nN 0\nD 0\nE 0 1 0\nR 0 1\nR 1 1\nQ\n','NO GRAPH\nOK\nINVALID\nINVALID\nINVALID\n0 INF\nOK\n0: 0 1\n0: 1'),
            ('N 1\n'+'X'*200+'\nD 0\nQ\n','OK\nINVALID\n0')]
        with tempfile.TemporaryDirectory() as t:
            ws=Workshop(Store(Path(t)/'db'))
            for inp,expected in cases:
                r=ws.execute({'files':files,'entry':'main.py','input':inp})
                self.assertEqual(r['status'],'OK',r)
                self.assertEqual(normalize(r['stdout']),expected,r)
if __name__=='__main__':unittest.main(verbosity=2)
