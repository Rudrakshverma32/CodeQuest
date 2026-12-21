"""Part 41 content, progress compatibility and opt-in isolated runtime verification."""
import os,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import COURSES,LESSONS,REVISION,Store
from engine.jobs import EXERCISES,normalize
from engine.runner import run

course=next(c for c in COURSES if c['id']=='dart')
class Part41(unittest.TestCase):
    def test_content(self):
        ids={l['id'] for l in course['lessons']}
        self.assertEqual(len(ids),52)
        self.assertEqual(ids,{r['id'] for r in REVISION if r['course']=='dart'})
        self.assertEqual(sum(len(EXERCISES[i]['tests']) for i in ids),187)
        self.assertTrue(all(len(EXERCISES[i]['tests'])>=3 for i in ids))
        self.assertTrue(all(not EXERCISES[i].get('study_only') for i in ids))
        self.assertEqual(len(LESSONS),1674)
        self.assertEqual(len({l['chapter'] for l in course['lessons']}),13)
    def test_progress(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'data.db'
            for i in ['dart-start','dart-lists','php-studio','dart-studio']:
                Store(p).action(i,'notes','saved '+i)
                self.assertTrue(Store(p).action(i,'submit',LESSONS[i]['answer'])['correct'])
            state=Store(p).state()
            for i in ['dart-start','dart-lists','php-studio','dart-studio']:
                self.assertEqual(state[i]['notes'],'saved '+i)
                self.assertTrue(state[i]['solved'])
    def test_restrictions(self):
        code="""import 'dart:io';
void main() async {
  print(!File('/etc/passwd').existsSync());
  try {File('/dart-sdk/write-test').writeAsStringSync('x');print(false);} on FileSystemException {print(true);}
  try {await Process.run('/bin/true',[]);print(false);} on ProcessException {print(true);}
  try {await ServerSocket.bind(InternetAddress.loopbackIPv4,0);print(false);} on SocketException {print(true);}
}"""
        result=run('dart',code)
        self.assertEqual(result['stdout'].splitlines(),['true']*4,result)
        self.assertNotEqual(run('dart','void main( {')['status'],'OK')
    def test_grading(self):
        from engine.jobs import Coding
        import time
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'db'
            c=Coding(Store(db))
            i='dart-studio'
            for src,status in [('void main(){print(0);}','Wrong Answer'),(EXERCISES[i]['solution'],'Accepted')]:
                job=c.start(i,'submit',src)['job']
                end=time.monotonic()+360
                while time.monotonic()<end:
                    result=c.poll(job)
                    if result['done']: break
                    time.sleep(.05)
                self.assertTrue(result['done'])
                self.assertEqual(result['result']['status'],status,result)
            self.assertTrue(Coding(Store(db)).state()[i]['solved'])
    @unittest.skipUnless(os.environ.get('CQ_VERIFY_DART')=='1','Set CQ_VERIFY_DART=1 on a supported isolated DART host')
    def test_isolated(self):
        for l in course['lessons']:
            e=EXERCISES[l['id']]
            cases=[(l['example'],'',l['output']),(l['snippet'],'',l['answer'])]
            cases.extend((e['solution'],t['input'],t['expected']) for t in e['tests'])
            for code,stdin,expected in cases:
                result=run('dart',code,stdin)
                self.assertEqual(result['status'],'OK',result)
                self.assertEqual(normalize(result['stdout']),normalize(expected),l['id'])
if __name__=='__main__':unittest.main()
