"""Part 35 content, progress compatibility and opt-in isolated runtime verification."""
import os,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import COURSES,LESSONS,REVISION,Store
from engine.jobs import EXERCISES,normalize
from engine.runner import run

course=next(c for c in COURSES if c['id']=='rust')
class Part35(unittest.TestCase):
    def test_content(self):
        ids={l['id'] for l in course['lessons']}
        self.assertEqual(len(ids),52)
        self.assertEqual(ids,{r['id'] for r in REVISION if r['course']=='rust'})
        self.assertEqual(sum(len(EXERCISES[i]['tests']) for i in ids),176)
        fixed={'rust-basics','rust-ownership'}
        for i in fixed:
            self.assertEqual([t['input'] for t in EXERCISES[i]['tests']],[''])
        self.assertTrue(all(len(EXERCISES[i]['tests'])>=3 for i in ids-fixed))
        self.assertTrue(all(not EXERCISES[i].get('study_only') for i in ids))
        self.assertEqual(len(LESSONS),1674)
        self.assertEqual(len({l['chapter'] for l in course['lessons']}),14)
    def test_progress(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'data.db'
            for i in ['rust-basics','rust-ownership','go-studio','rust-studio']:
                Store(p).action(i,'notes','saved '+i)
                self.assertTrue(Store(p).action(i,'submit',LESSONS[i]['answer'])['correct'])
            state=Store(p).state()
            for i in ['rust-basics','rust-ownership','go-studio','rust-studio']:
                self.assertEqual(state[i]['notes'],'saved '+i)
                self.assertTrue(state[i]['solved'])
    def test_restrictions(self):
        code="""fn main(){
        println!("{} {} {}",std::fs::read("/etc/passwd").is_err(),
        std::net::TcpListener::bind("127.0.0.1:0").is_err(),
        std::process::Command::new("/bin/true").status().is_err());}"""
        result=run('rust',code)
        self.assertEqual(result['stdout'].strip(),'true true true',result)
        self.assertEqual(run('rust','fn main(){let s=String::new();let t=s;drop(s);}')['status'],'Compilation Error')
    def test_grading(self):
        from engine.jobs import Coding
        import time
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'db'
            c=Coding(Store(db))
            i='rust-studio'
            for src,status in [('fn main(){println!("0");}','Wrong Answer'),(EXERCISES[i]['solution'],'Accepted')]:
                job=c.start(i,'submit',src)['job']
                end=time.monotonic()+60
                while time.monotonic()<end:
                    result=c.poll(job)
                    if result['done']: break
                    time.sleep(.05)
                self.assertTrue(result['done'])
                self.assertEqual(result['result']['status'],status,result)
            self.assertTrue(Coding(Store(db)).state()[i]['solved'])
    @unittest.skipUnless(os.environ.get('CQ_VERIFY_RUST')=='1','Set CQ_VERIFY_RUST=1 on a supported isolated Rust host')
    def test_isolated(self):
        for l in course['lessons']:
            e=EXERCISES[l['id']]
            cases=[(l['example'],'',l['output']),(l['snippet'],'',l['answer'])]
            cases.extend((e['solution'],t['input'],t['expected']) for t in e['tests'])
            for code,stdin,expected in cases:
                result=run('rust',code,stdin)
                self.assertEqual(result['status'],'OK',result)
                self.assertEqual(normalize(result['stdout']),normalize(expected),l['id'])
if __name__=='__main__':unittest.main()
