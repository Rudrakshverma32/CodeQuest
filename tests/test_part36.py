"""Part 36 content, progress compatibility and opt-in isolated runtime verification."""
import os,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import COURSES,LESSONS,REVISION,Store
from engine.jobs import EXERCISES,normalize
from engine.runner import run

course=next(c for c in COURSES if c['id']=='csharp')
class Part36(unittest.TestCase):
    def test_content(self):
        ids={l['id'] for l in course['lessons']}
        self.assertEqual(len(ids),52)
        self.assertEqual(ids,{r['id'] for r in REVISION if r['course']=='csharp'})
        self.assertEqual(sum(len(EXERCISES[i]['tests']) for i in ids),177)
        fixed={'csharp-basics','csharp-arrays'}
        for i in fixed:
            self.assertEqual([t['input'] for t in EXERCISES[i]['tests']],[''])
        self.assertTrue(all(len(EXERCISES[i]['tests'])>=3 for i in ids-fixed))
        self.assertTrue(all(not EXERCISES[i].get('study_only') for i in ids))
        self.assertEqual(len(LESSONS),1674)
        self.assertEqual(len({l['chapter'] for l in course['lessons']}),13)
    def test_progress(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'data.db'
            for i in ['csharp-basics','csharp-arrays','rust-studio','csharp-studio']:
                Store(p).action(i,'notes','saved '+i)
                self.assertTrue(Store(p).action(i,'submit',LESSONS[i]['answer'])['correct'])
            state=Store(p).state()
            for i in ['csharp-basics','csharp-arrays','rust-studio','csharp-studio']:
                self.assertEqual(state[i]['notes'],'saved '+i)
                self.assertTrue(state[i]['solved'])
    def test_restrictions(self):
        code="""using System;
class Program {
 static void Main(){
 Console.WriteLine(System.IO.File.Exists("/etc/passwd"));
 try {var s=new System.Net.Sockets.TcpListener(System.Net.IPAddress.Loopback,0);s.Start();Console.WriteLine("open");}
 catch(Exception){Console.WriteLine("blocked");}
 try {System.Diagnostics.Process.Start("/bin/true");Console.WriteLine("open");}
 catch(Exception){Console.WriteLine("blocked");}
 }}"""
        result=run('csharp',code)
        self.assertEqual(result['stdout'].splitlines(),['False','blocked','blocked'],result)
        self.assertEqual(run('csharp','class P { static void Main(){int n="bad";} }')['status'],'Compilation Error')
    def test_grading(self):
        from engine.jobs import Coding
        import time
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'db'
            c=Coding(Store(db))
            i='csharp-studio'
            for src,status in [('class P {static void Main(){System.Console.WriteLine(0);}}','Wrong Answer'),(EXERCISES[i]['solution'],'Accepted')]:
                job=c.start(i,'submit',src)['job']
                end=time.monotonic()+60
                while time.monotonic()<end:
                    result=c.poll(job)
                    if result['done']: break
                    time.sleep(.05)
                self.assertTrue(result['done'])
                self.assertEqual(result['result']['status'],status,result)
            self.assertTrue(Coding(Store(db)).state()[i]['solved'])
    @unittest.skipUnless(os.environ.get('CQ_VERIFY_CSHARP')=='1','Set CQ_VERIFY_CSHARP=1 on a supported isolated C# host')
    def test_isolated(self):
        for l in course['lessons']:
            e=EXERCISES[l['id']]
            cases=[(l['example'],'',l['output']),(l['snippet'],'',l['answer'])]
            cases.extend((e['solution'],t['input'],t['expected']) for t in e['tests'])
            for code,stdin,expected in cases:
                result=run('csharp',code,stdin)
                self.assertEqual(result['status'],'OK',result)
                self.assertEqual(normalize(result['stdout']),normalize(expected),l['id'])
if __name__=='__main__':unittest.main()
