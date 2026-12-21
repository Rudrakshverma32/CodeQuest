"""Validate the new revision bank and its public API on the actual local server."""
import json,tempfile,threading,unittest,urllib.request,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine.version import VERSION
from app import REVISION,LESSONS,COURSES,make_server
class RevisionTests(unittest.TestCase):
    def test_bank(self):
        self.assertEqual(len(REVISION),1674);self.assertEqual(len({x['id'] for x in REVISION}),len(REVISION)); course_by_lesson={l['id']:c['id'] for c in COURSES for l in c['lessons']}
        for x in REVISION:
            self.assertIn(x['id'],LESSONS);self.assertEqual(x['course'],course_by_lesson[x['id']]);self.assertTrue(x['front'] and x['explanation']);self.assertGreaterEqual(len(x['choices']),3);self.assertIn(x['correct'],range(len(x['choices'])));self.assertEqual(x['back'],x['choices'][x['correct']])
    def test_http_bootstrap(self):
        with tempfile.TemporaryDirectory() as d:
            s=make_server(0,Path(d)/'test.db');t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
            try:
                with urllib.request.urlopen(f'http://127.0.0.1:{s.server_port}/api/bootstrap') as r:
                    data=json.load(r)
                    self.assertEqual(data['revision'],REVISION)
                    self.assertEqual(data['version'],VERSION)
                with urllib.request.urlopen(f'http://127.0.0.1:{s.server_port}/api/health') as r: self.assertEqual(json.load(r)['version'],VERSION)
            finally:s.shutdown();s.server_close();t.join()
if __name__=='__main__':unittest.main(verbosity=2)
