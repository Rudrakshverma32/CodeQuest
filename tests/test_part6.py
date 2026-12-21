"""Part 6 content and installation diagnostics regression tests."""
import unittest,sys,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app import LESSONS,REVISION
from engine.jobs import EXERCISES
from tools.diagnose import http_check
class Part6Tests(unittest.TestCase):
    def test_elite(self):
        elite={k for k,v in LESSONS.items() if v.get('elite')};self.assertEqual(len(elite),701)
        self.assertTrue(elite<=set(EXERCISES));self.assertTrue(elite<={x['id'] for x in REVISION})
        for key in elite:self.assertEqual(len(EXERCISES[key]['hints']),4);self.assertGreaterEqual(len(EXERCISES[key]['tests']),3)
    def test_roadmap_references(self):
        js=(ROOT/'static/app.js').read_text(encoding='utf-8');routes=js.split('const JOURNEYS=')[1].split('function elitePage')[0]
        ids=re.findall(r"'((?:py|c|cpp|dsa|js|sql|html|css)-[a-z-]+)'",routes);self.assertGreater(len(ids),40);self.assertTrue(set(ids)<=set(LESSONS))
    def test_loopback_diagnostics(self):self.assertTrue(http_check()['ok'])
if __name__=='__main__':unittest.main(verbosity=2)
