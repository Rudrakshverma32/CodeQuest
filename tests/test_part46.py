"""Part 46 content, progress compatibility and opt-in isolated runtime verification."""
import os,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import COURSES,LESSONS,REVISION,Store
from engine.jobs import EXERCISES,normalize
from engine.runner import run

course=next(c for c in COURSES if c['id']=='applied-ai')
class Part46(unittest.TestCase):
    def test_content(self):
        ids={l['id'] for l in course['lessons']}
        self.assertEqual(len(ids),52)
        self.assertEqual(ids,{r['id'] for r in REVISION if r['course']=='applied-ai'})
        self.assertEqual(sum(len(EXERCISES[i]['tests']) for i in ids),192)
        self.assertTrue(all(len(EXERCISES[i]['tests'])>=3 for i in ids))
        self.assertTrue(all(not EXERCISES[i].get('study_only') for i in ids))
        self.assertEqual(len(LESSONS),1674)
        self.assertEqual(len({l['chapter'] for l in course['lessons']}),13)
    def test_progress(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'data.db'
            for i in ['ai-tokenize','ai-retrieval','php-studio','ai-studio']:
                Store(p).action(i,'notes','saved '+i)
                self.assertTrue(Store(p).action(i,'submit',LESSONS[i]['answer'])['correct'])
            state=Store(p).state()
            for i in ['ai-tokenize','ai-retrieval','php-studio','ai-studio']:
                self.assertEqual(state[i]['notes'],'saved '+i)
                self.assertTrue(state[i]['solved'])
    def test_catalog(self):
        self.assertEqual(len(COURSES),28)
        self.assertTrue(all(c.get('curriculum_status')=='core_path_complete' for c in COURSES))
        ids=[l['id'] for c in COURSES for l in c['lessons']]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(set(ids),set(EXERCISES))
        self.assertEqual(set(ids),{r['id'] for r in REVISION})
        self.assertFalse(any(e.get('study_only') for e in EXERCISES.values()))
        for c in COURSES:
            self.assertTrue(c.get('mastery_guide'),c['id'])
            for l in c['lessons']:
                self.assertTrue(EXERCISES[l['id']]['tests'])
                for k in l.get('prerequisites',[]):
                    self.assertIn(k,LESSONS)
    def test_routing(self):
        for query,expected in [('refund refund','REVIEW'),('SIZE Chart track delivery','REVIEW'),('Track my order','TRACK_ORDER C 2')]:
            result=run('python',EXERCISES['ai-studio']['solution'],query)
            self.assertEqual(result['stdout'].strip(),expected)
    def test_grading(self):
        from engine.jobs import Coding
        import time
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'db'
            c=Coding(Store(db))
            i='ai-studio'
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
    @unittest.skipUnless(os.environ.get('CQ_VERIFY_AI')=='1','Set CQ_VERIFY_AI=1 on a supported scientific Python host')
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
