"""New advanced lessons and capstone verification."""
import json,sys,tempfile,unittest,os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app import LESSONS,REVISION,Store,normalize
from engine.jobs import EXERCISES
from engine.runner import run
from engine.workshop import Workshop,TEMPLATES,pack_zip,unpack_zip
IDS=json.loads((ROOT/'tests/part12_ids.json').read_text(encoding='utf-8'))
class Part12(unittest.TestCase):
    def test_content(self):
        self.assertEqual(len(set(IDS)),12);self.assertEqual(len(LESSONS),1674);self.assertEqual(len(REVISION),1674)
        for i in IDS:
            l=LESSONS[i];e=EXERCISES[i];self.assertTrue(l['elite']);self.assertEqual(l['language'],e['language']);self.assertEqual(len(l['hints']),4);self.assertEqual(len(e['hints']),4);self.assertEqual(len(e['tests']),3);self.assertTrue(e['solution'] and e['starter']);self.assertTrue(any(x['id']==i for x in REVISION))
    def test_references(self):
        cases=[]
        for i in (os.environ.get("CQ_PART12_REFERENCE_IDS", "").split() or IDS):
            if i not in IDS: raise ValueError("Unknown Part 12 lesson")
            l,e=LESSONS[i],EXERCISES[i];lang=e['language']
            cases += [(i,'example',lang,l['example'],'',l['output']),(i,'trace',lang,l['snippet'],'',l['answer'])]
            cases += [(i,'coding',lang,e['solution'],t['input'],t['expected']) for t in e['tests']]
        def verify(c):return c,run(c[2],c[3],c[4])
        with ThreadPoolExecutor(max_workers=2) as pool:
            for (i,kind,_,code,inp,expected),r in pool.map(verify,cases):
                with self.subTest(lesson=i,kind=kind,inp=inp):
                    self.assertEqual(r['status'],'OK',r);self.assertEqual(normalize(r['stdout']),normalize(expected),r);print(i,kind,'PASS',flush=True)
    def test_library(self):
        with tempfile.TemporaryDirectory() as t:
            ws=Workshop(Store(Path(t)/'db'));p=ws.change({'action':'create','name':'Library','template':'library'});self.assertEqual(p['files'],TEMPLATES['library']);self.assertEqual(unpack_zip(pack_zip(p['files'])),p['files'])
            for inp,out in [('ADD A Data structures\nBORROW A\nREPORT\nRETURN A\nREPORT\nQUIT\n','ADDED\nBORROWED\nTotal: 1; Borrowed: 1\nRETURNED\nTotal: 1; Borrowed: 0'),('BORROW A\nADD A First\nADD A Duplicate\nBORROW A\nBORROW A\nRETURN A\nRETURN A\nBAD\nQUIT\n','MISSING\nADDED\nDUPLICATE\nBORROWED\nUNAVAILABLE\nRETURNED\nNOT BORROWED\nINVALID'),('REPORT\n','Total: 0; Borrowed: 0')]:
                r=ws.execute({'files':p['files'],'entry':'main.py','input':inp});self.assertEqual(r['status'],'OK',r);self.assertEqual(normalize(r['stdout']),out)
            r=ws.execute({'files':p['files'],'entry':'test_catalog.py'});self.assertEqual(r['status'],'OK',r);self.assertIn('Ran 2 tests',r['stderr']);self.assertIn('OK',r['stderr'])
    def test_web_export(self):
        files=TEMPLATES['webquiz'];self.assertEqual(set(files),{'index.html','style.css','quiz.js','README.md'});self.assertEqual(unpack_zip(pack_zip(files)),files);self.assertIn('export',files['README.md'].lower());self.assertNotIn('http',files['index.html'])
if __name__=='__main__':unittest.main(verbosity=2)
