"""Part 45 content, progress compatibility and opt-in isolated runtime verification."""
import os,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import COURSES,LESSONS,REVISION,Store
from engine.jobs import EXERCISES,normalize
from engine.runner import run

course=next(c for c in COURSES if c['id']=='deep-learning')
class Part45(unittest.TestCase):
    def test_content(self):
        ids={l['id'] for l in course['lessons']}
        self.assertEqual(len(ids),52)
        self.assertEqual(ids,{r['id'] for r in REVISION if r['course']=='deep-learning'})
        self.assertEqual(sum(len(EXERCISES[i]['tests']) for i in ids),173)
        self.assertTrue(all(len(EXERCISES[i]['tests'])>=3 for i in ids))
        self.assertTrue(all(not EXERCISES[i].get('study_only') for i in ids))
        self.assertEqual(len(LESSONS),1674)
        self.assertEqual(len({l['chapter'] for l in course['lessons']}),13)
    def test_progress(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'data.db'
            for i in ['dl-perceptron','dl-xor','php-studio','dl-studio']:
                Store(p).action(i,'notes','saved '+i)
                self.assertTrue(Store(p).action(i,'submit',LESSONS[i]['answer'])['correct'])
            state=Store(p).state()
            for i in ['dl-perceptron','dl-xor','php-studio','dl-studio']:
                self.assertEqual(state[i]['notes'],'saved '+i)
                self.assertTrue(state[i]['solved'])
    def test_gradients(self):
        from fractions import Fraction as F
        for row in EXERCISES['dl-studio']['tests']:
            if row['expected']=='INVALID':continue
            a,y,w,b,v,c=map(int,row['input'].split(','))
            pred,*grad,new=map(F,row['expected'].split())
            def forward(w,b,v,c):return v*max(0,w*a+b)+c
            self.assertEqual(pred,forward(w,b,v,c))
            theta=[w,b,v,c]
            if w*a+b!=0:
                for i,g in enumerate(grad):
                    def loss(h):
                        args=theta.copy()
                        args[i]+=h
                        return (forward(*args)-y)**2/2
                    h=F(1,10000)
                    self.assertEqual(g,(loss(h)-loss(-h))/(2*h))
            self.assertEqual(new,forward(*(p-g/10 for p,g in zip(theta,grad))))
    def test_grading(self):
        from engine.jobs import Coding
        import time
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'db'
            c=Coding(Store(db))
            i='dl-studio'
            for src,status in [('print(0)','Wrong Answer'),(EXERCISES[i]['solution'],'Accepted')]:
                job=c.start(i,'submit',src)['job']
                end=time.monotonic()+360
                while time.monotonic()<end:
                    result=c.poll(job)
                    if result['done']: break
                    time.sleep(.05)
                self.assertTrue(result['done'])
                self.assertEqual(result['result']['status'],status,result)
            self.assertTrue(Coding(Store(db)).state()[i]['solved'])
    @unittest.skipUnless(os.environ.get('CQ_VERIFY_DL')=='1','Set CQ_VERIFY_DL=1 on a supported scientific Python host')
    def test_isolated(self):
        for l in course['lessons']:
            e=EXERCISES[l['id']]
            cases=[(l['example'],'',l['output']),(l['snippet'],'',l['answer'])]
            cases.extend((e['solution'],t['input'],t['expected']) for t in e['tests'])
            for code,stdin,expected in cases:
                result=run(e.get('runtime','python'),code,stdin)
                self.assertEqual(result['status'],'OK',result)
                self.assertEqual(normalize(result['stdout']),normalize(expected),l['id'])
if __name__=='__main__':unittest.main()
