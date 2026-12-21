"""Part 16: curriculum, isolated Bash and actual judge checks."""
import json, os, sys, tempfile, time, unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app import COURSES, LESSONS, REVISION, Store
from engine.jobs import EXERCISES, Coding, normalize
from engine.runner import run, LANGS
IDS=json.loads((ROOT/'tests/part16_ids.json').read_text(encoding='utf-8'))
class Part16(unittest.TestCase):
    def test_content(self):
        self.assertEqual(len(IDS),13);self.assertEqual(len(COURSES),28);self.assertEqual(len(LESSONS),1674);self.assertEqual(len(REVISION),1674)
        for i in IDS:
            l,e=LESSONS[i],EXERCISES[i];self.assertEqual(len(l['hints']),4);self.assertEqual(len(e['hints']),4);self.assertTrue(e['tests']);self.assertEqual(l['language'],e['language'])
    def test_references(self):
        for i in (os.environ.get('CQ_PART16_IDS','').split() or IDS):
            self.assertIn(i,IDS);l,e=LESSONS[i],EXERCISES[i];lang=e['language']
            if e.get('study_only'):continue
            cases=[('example',l['example'],'',l['output']),('trace',l['snippet'],'',l['answer'])]+[('coding',e['solution'],t['input'],t['expected']) for t in e['tests']]
            for kind,code,inp,expected in cases:
                with self.subTest(i=i,kind=kind,inp=inp):
                    r=run(lang,code,inp);self.assertEqual(r['status'],'OK',r);self.assertEqual(normalize(r['stdout']),normalize(expected),r);print(i,kind,'PASS',flush=True)
    def test_bash_security(self):
        r=run('bash','if [[ -r /etc/passwd || -r /proc/1/environ || -r /root/.bashrc ]]; then echo BAD; else echo blocked; fi');self.assertEqual((r['status'],r['stdout'].strip()),('OK','blocked'),r)
        r=run('bash','(echo BAD)');self.assertNotEqual(r['status'],'OK',r);self.assertNotIn('BAD',r['stdout'])
        r=run('bash','if echo test >/dev/tcp/127.0.0.1/80; then echo BAD; else echo blocked; fi');self.assertEqual((r['status'],r['stdout'].strip()),('OK','blocked'),r)
        self.assertEqual(run('bash','while :; do :; done')['status'],'Time Limit Exceeded')
        with patch.dict(LANGS,{'bash':''}):self.assertEqual(run('bash','echo x')['status'],'Unavailable')
    def test_r_grading_enabled(self):
        for i in ('r-vectors','r-missing'):
            self.assertFalse(EXERCISES[i].get('study_only'))
        with patch.dict(LANGS,{'r':''}):
            self.assertEqual(run('r','cat(1)')['status'],'Unavailable')
    def test_submission(self):
        with tempfile.TemporaryDirectory() as t:
            c=Coding(Store(Path(t)/'db'));i='bash-loops';j=c.start(i,'submit',EXERCISES[i]['solution'])['job'];end=time.monotonic()+20
            while time.monotonic()<end:
                p=c.poll(j)
                if p['done']:break
                time.sleep(.05)
            self.assertTrue(p['done']);self.assertEqual(p['result']['status'],'Accepted',p);self.assertEqual(c.state()[i]['solved'],1)
if __name__=='__main__':unittest.main(verbosity=2)
