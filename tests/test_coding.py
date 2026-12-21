import tempfile, time, unittest, sys, threading, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import Store, make_server, LESSONS
from engine.jobs import Coding, EXERCISES, public_exercises, normalize
from engine.runner import run, readiness
class CodingTests(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/'db'; self.coding=Coding(Store(self.path))
    def tearDown(self): self.tmp.cleanup()
    def wait(self,j):
        for _ in range(2000):
            p=self.coding.poll(j)
            if p['done']: return p['result']
            time.sleep(.05)
        self.fail('Job timeout')
    def test_reference_cases(self):
        self.assertTrue(readiness()['ready']); self.assertEqual(set(EXERCISES),set(LESSONS))
        cases=[(i,e,case) for i,e in EXERCISES.items() if not e.get("study_only") for case in e['tests']]
        def check(item):
            i,e,case=item; return (i,case,run(e.get('runtime',e['language']),e['solution'],case['input']))
        with ThreadPoolExecutor(max_workers=4) as pool:
            for i,case,r in pool.map(check,cases):
                with self.subTest(lesson=i,case=case):
                    self.assertEqual(r['status'],'OK',r); self.assertEqual(normalize(r['stdout']),normalize(case['expected']))
    def test_errors_and_limits(self):
        for lang,code,expected in [('c','int main( {','Compilation Error'),('cpp','int main( {','Compilation Error'),('python','1/0','Runtime Error'),('python','while True: pass','Time Limit Exceeded'),('python','print("a"*100000)','Output Limit Exceeded')]:
            with self.subTest(lang=lang,expected=expected): self.assertEqual(run(lang,code)['status'],expected)
    def test_isolation(self):
        secret=Path(self.tmp.name)/'private'; secret.write_text('PRIVATE_MARKER', encoding='utf-8')
        code=f'''import os, socket\nfor path in [{str(secret)!r}, '/etc/passwd', '/proc/1/environ']:\n    try: open(path).read(); print('BAD READ')\n    except OSError: print('blocked')\ntry: socket.socket(); print('BAD SOCKET')\nexcept OSError: print('blocked')\ntry: os.fork(); print('BAD FORK')\nexcept OSError: print('blocked')\ntry: open('/usr/cq-test-write','w'); print('BAD WRITE')\nexcept OSError: print('blocked')\n'''
        r=run('python',code); self.assertEqual(r['status'],'OK',r); self.assertEqual(r['stdout'].splitlines(),['blocked']*6); self.assertFalse(Path('/usr/cq-test-write').exists())
    def test_cancel_and_busy(self):
        j=self.coding.start('py-loop','run','while True: pass')['job']
        second=self.coding.start('py-loop','run','print(1)')['job']
        self.assertTrue(self.coding.poll(second)['queued'])
        self.assertEqual(self.coding.poll(second,True)['result']['status'],'Cancelled')
        self.coding.poll(j,True); self.assertEqual(self.wait(j)['status'],'Cancelled')
    def test_judging_and_persistence(self):
        i='py-vars'; bad=self.wait(self.coding.start(i,'submit','print(10)')['job']); self.assertEqual((bad['status'],bad['passed']),('Wrong Answer',1)); self.assertNotIn('expected',bad)
        alt='print(sum(int(input()) for _ in range(2)))'; self.assertEqual(self.wait(self.coding.start(i,'submit',alt)['job'])['status'],'Accepted'); self.assertEqual(self.wait(self.coding.start(i,'submit',alt)['job'])['status'],'Accepted')
        p=Coding(Store(self.path)).state()[i]; self.assertEqual((p['solved'],p['attempts'],p['draft']),(1,3,alt))
    def test_hints_and_private_content(self):
        i='py-vars'; p=public_exercises()[i]; self.assertNotIn('solution',p); self.assertNotIn('tests',p); self.assertNotIn('hints',p)
        for j in range(6): self.assertEqual(self.coding.change(i,'hint')['hints'],min(j+1,4))
        self.assertEqual(self.coding.change(i,'solution')['solution']['code'],EXERCISES[i]['solution'])
    def test_http_coding(self):
        s=make_server(0,self.path); t=threading.Thread(target=s.serve_forever,daemon=True); t.start(); url=f'http://127.0.0.1:{s.server_port}'
        def get(path,body=None):
            req=urllib.request.Request(url+path,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'}); return json.load(urllib.request.urlopen(req))
        try:
            self.assertIn('coding',get('/api/bootstrap')); self.assertTrue(get('/api/runtime')['ready']); j=get('/api/code/start',dict(lesson='py-vars',mode='run',code='print(input())',input='hello\n'))['job']
            for _ in range(200):
                r=get('/api/code/poll',{'job':j})
                if r['done']: break
                time.sleep(.05)
            self.assertEqual(r['result']['stdout'],'hello\n')
        finally: s.shutdown(); s.server_close(); t.join()
