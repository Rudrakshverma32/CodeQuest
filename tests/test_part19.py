"""All C++17 references, capstone, stable IDs and judge integration."""
import json,sys,tempfile,unittest,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app import COURSES, LESSONS, REVISION, Store, public_courses
from engine.jobs import EXERCISES, Coding, normalize
from engine.runner import run
from engine.workshop import TEMPLATES, Workshop,pack_zip,unpack_zip
C=next(c for c in COURSES if c['id']=='cpp')
IDS=json.loads((ROOT/'tests/part19_ids.json').read_text(encoding='utf-8'))
def check(item):
    i,kind,code,inp,expected=item
    r=run('cpp',code,inp)
    if r['status']!='OK' or normalize(r['stdout'])!=normalize(expected):raise AssertionError((i,kind,inp,expected,r))
    return i,kind
class Part19(unittest.TestCase):
    def test_curriculum(self):
        self.assertEqual(len(C['lessons']),58);self.assertEqual(len(IDS),45)
        self.assertEqual(C['curriculum_status'],'core_path_complete')
        self.assertEqual({c['id'] for c in COURSES if c.get('curriculum_status')=='core_path_complete'},{'c','cpp','python','dsa','java','html','css','javascript','typescript','sql','dbms','backend-web','os','software-engineering','bash','go','rust','csharp','kotlin','php','ruby','lua','dart','r','data-science','machine-learning','deep-learning','applied-ai'})
        self.assertEqual(len(COURSES),28)
        self.assertEqual({l['id'] for l in C['lessons']},{r['id'] for r in REVISION if r['course']=='cpp'})
        self.assertEqual({l['level'] for l in C['lessons']},{'Beginner','Intermediate','Advanced','Expert'})
        for i in IDS:
            self.assertGreaterEqual(len(EXERCISES[i]['tests']),3);self.assertTrue(LESSONS[i]['objectives'])
        public=next(c for c in public_courses() if c['id']=='cpp');self.assertNotIn('answer',public['lessons'][0])
    def test_all_cpp_references(self):
        items=[]
        for l in C['lessons']:
            i=l['id'];e=EXERCISES[i]
            items.extend([(i,'example',l['example'],'',l['output']),(i,'trace',l['snippet'],'',l['answer'])])
            items.extend((i,'coding',e['solution'],t['input'],t['expected']) for t in e['tests'])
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
            for i in ('c-hello','cpp-hello'):self.assertTrue(s.action(i,'submit',LESSONS[i]['answer'])['correct'])
            i='cpp-variant';s.action(i,'notes','variant mastery')
            c=Coding(s)
            for code,expected in [('#include <iostream>\nint main(){std::cout<<"0";}','Wrong Answer'),(EXERCISES[i]['solution'],'Accepted')]:
                j=c.start(i,'submit',code)['job'];end=time.monotonic()+60
                while time.monotonic()<end:
                    res=c.poll(j)
                    if res['done']:break
                    time.sleep(.05)
                self.assertTrue(res['done']);self.assertEqual(res['result']['status'],expected,res)
            self.assertEqual(Coding(Store(p)).state()[i]['solved'],1)
            self.assertEqual(Store(p).state()['cpp-hello']['solved'],1)
            self.assertEqual(Store(p).state()['c-hello']['solved'],1)
            self.assertEqual(Store(p).state()[i]['notes'],'variant mastery')
    def test_capstone(self):
        files=TEMPLATES['cpp-task-tracker'];self.assertEqual(unpack_zip(pack_zip(files)),files)
        cases=[
          ('TEST\nQ\n','PASS'),
          ('T\nA 1 2\nA 2 9\nA 3 9\nA 2 3\nD 1\nD 1\nD 8\nP\nT\nQ\n','0 0\nOK\nOK\nOK\nDUPLICATE\nOK\nALREADY\nMISSING\n2:9 3:9\n3 1'),
          ('A 0 5\nA 1 10\nA 2 999999999999999999999\nT extra\nD x\nA 2 0\nT\nQ\n','INVALID\nINVALID\nINVALID\nINVALID\nINVALID\nOK\n1 0'), ('A 7 5xyz\nD 7\n'+'X'*140+'\nP\nT\nQ\n','INVALID\nMISSING\nINVALID\nEMPTY\n0 0')]
        with tempfile.TemporaryDirectory() as t:
            ws=Workshop(Store(Path(t)/'db'))
            for inp,expected in cases:
                r=ws.execute({'files':files,'entry':'main.cpp','input':inp});self.assertEqual(r['status'],'OK',r);self.assertEqual(normalize(r['stdout']),expected,r)
if __name__=='__main__':unittest.main(verbosity=2)
