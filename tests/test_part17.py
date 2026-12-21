"""Part 17: run the new original references through the actual isolated engine."""
import json, os, sys, tempfile, time, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app import COURSES, LESSONS, REVISION, Store
from engine.jobs import EXERCISES, Coding, normalize, public_exercises
from engine.runner import run
IDS=json.loads((ROOT/'tests/part17_ids.json').read_text(encoding='utf-8'))
class Part17(unittest.TestCase):
 def test_content(self):
  self.assertEqual(len(IDS),10);self.assertEqual(len(COURSES),28);self.assertEqual(len(LESSONS),1674);self.assertEqual(len(REVISION),1674)
  for i in IDS:
   l,e=LESSONS[i],EXERCISES[i];self.assertTrue(l['elite']);self.assertEqual(len(l['hints']),4);self.assertEqual(len(e['hints']),4);self.assertEqual(l['language'],e['language']);self.assertGreaterEqual(len(e['tests']),3)
   self.assertIn(i,{v['id'] for v in REVISION})
  js=(ROOT/'static/app.js').read_text(encoding='utf-8');self.assertIn('interview-trees-graphs',(ROOT/'static/articles.json').read_text(encoding='utf-8'));self.assertIn('Graph and DP interview round',js)
 def test_references(self):
  for i in (os.environ.get('CQ_PART17_IDS','').split() or IDS):
   self.assertIn(i,IDS);l,e=LESSONS[i],EXERCISES[i]
   cases=[('example',l['example'],'',l['output']),('trace',l['snippet'],'',l['answer'])]+[('coding',e['solution'],t['input'],t['expected']) for t in e['tests']]
   for kind,code,inp,expected in cases:
    with self.subTest(i=i,kind=kind,inp=inp):
     r=run(e['language'],code,inp);self.assertEqual(r['status'],'OK',r);self.assertEqual(normalize(r['stdout']),normalize(expected),r);print(i,kind,'PASS',flush=True)
 def test_submission_persists(self):
  with tempfile.TemporaryDirectory() as t:
   path=Path(t)/'db';c=Coding(Store(path));i='dsa-fenwick'
   for code,expected in [('print(0)','Wrong Answer'),(EXERCISES[i]['solution'],'Accepted')]:
    j=c.start(i,'submit',code)['job'];end=time.monotonic()+25
    while time.monotonic()<end:
     p=c.poll(j)
     if p['done']:break
     time.sleep(.05)
    self.assertTrue(p['done']);self.assertEqual(p['result']['status'],expected,p)
   self.assertEqual(Coding(Store(path)).state()[i]['solved'],1)
if __name__=='__main__':unittest.main(verbosity=2)
