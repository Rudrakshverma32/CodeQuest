import json, os, tempfile, threading, unittest, urllib.request, urllib.error, subprocess, shutil, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import Store, COURSES, LESSONS, make_server, normalize
from engine.jobs import EXERCISES

class Core(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/'test.db'; self.store=Store(self.path)
    def tearDown(self): self.tmp.cleanup()
    def test_content_schema(self):
        self.assertEqual(len(LESSONS),sum(len(c['lessons']) for c in COURSES))
        for l in LESSONS.values():
            for k in ['title','concept','minutes','explanation','example','output','mistake','question','snippet','answer','solution']: self.assertTrue(l[k],(l['id'],k))
            self.assertEqual(len(l['hints']),4); self.assertTrue(all(l['hints']))
    def test_progress_and_repeated_correct(self):
        self.assertFalse(self.store.action('py-vars','submit','29')['correct'])
        self.assertTrue(self.store.action('py-vars','submit','30\n')['correct'])
        self.assertTrue(self.store.action('py-vars','submit','30')['correct'])
        self.assertFalse(self.store.action('py-vars','submit','0')['correct'])
        p=Store(self.path).state()['py-vars']; self.assertEqual((p['solved'],p['attempts']),(1,4))
    def test_hints_solution(self):
        for i in range(1,7): self.assertEqual(self.store.action('py-if','hint')['progress']['hints'],min(i,4))
        self.assertNotIn('solution',self.store.action('py-if','draft','x'))
        self.assertEqual(self.store.action('py-if','solution')['solution']['answer'],'Keep practicing')
    def test_notes_draft_bookmark(self):
        self.store.action('py-hello','notes','<script>text</script>'); self.store.action('py-hello','draft','CodeQuest'); self.store.action('py-hello','bookmark')
        p=Store(self.path).state()['py-hello']; self.assertEqual((p['notes'],p['draft'],p['bookmark']),('<script>text</script>','CodeQuest',1))
        self.assertEqual(self.store.action('py-hello','bookmark')['progress']['bookmark'],0)
    def test_bad_input(self):
        for args in [('invalid','hint'),('py-if','invalid'),('py-if','notes',4),('py-if','submit','x'*8001)]:
            with self.assertRaises(ValueError): self.store.action(*args)
    def test_http(self):
        s=make_server(0,Path(self.tmp.name)/'http.db'); t=threading.Thread(target=s.serve_forever,daemon=True); t.start(); url=f'http://127.0.0.1:{s.server_port}'
        try:
            with urllib.request.urlopen(url+'/api/bootstrap') as r: d=json.load(r)
            self.assertNotIn('answer',d['courses'][0]['lessons'][0]); self.assertEqual(d['solutions'],{})
            req=urllib.request.Request(url+'/api/action',data=json.dumps({'lesson':'py-if','action':'solution'}).encode(),headers={'Content-Type':'application/json'})
            with urllib.request.urlopen(req) as r: self.assertIn('solution',json.load(r))
            with urllib.request.urlopen(url+'/api/bootstrap') as r: self.assertIn('py-if',json.load(r)['solutions'])
            for path,headers,code in [('/missing',{},404),('/api/health',{'Host':'evil.test'},403)]:
                with self.assertRaises(urllib.error.HTTPError) as e: urllib.request.urlopen(urllib.request.Request(url+path,headers=headers))
                self.assertEqual(e.exception.code,code)
            bad=urllib.request.Request(url+'/api/action',data=b'{}',headers={'Content-Type':'application/json','Origin':'https://evil.test'})
            with self.assertRaises(urllib.error.HTTPError) as e: urllib.request.urlopen(bad)
            self.assertEqual(e.exception.code,403)
        finally: s.shutdown(); s.server_close(); t.join()
    def test_reference_examples_and_questions(self):
        for c in COURSES:
            if c['id'] in ('c','cpp') and not shutil.which('gcc' if c['id']=='c' else 'g++'): self.fail('Compiler missing; cannot verify all reference examples')
            for l in c['lessons']:
                for src,expected in [(l['example'],l['output']),(l['snippet'],l['answer'])]:
                    with self.subTest(lesson=l['id'],source=src):
                        if l['language'] not in ('python','c','cpp'):
                            from test_curriculum import validate_one
                            validate_one((l['id'],'core',l['language'],src,[('',expected)])); continue
                        root=Path(self.tmp.name); ext={'python':'py','c':'c','cpp':'cpp'}[l.get('language',c['id'])]; f=root/('sample.'+ext); f.write_text(src,encoding='utf-8')
                        if ext=='py': cmd=[sys.executable,'-X','utf8',str(f)]
                        else:
                            compiler=['gcc','-std=gnu17'] if ext=='c' else ['g++','-std=gnu++17']
                            if sys.platform=='win32' and ext=='c' and 'tmpfile' in src:
                                compiler.extend(['-include',str(Path(__file__).resolve().parents[1]/'engine/windows_stdio.h')])
                            exe=root/('sample.exe' if sys.platform=='win32' else 'sample'); subprocess.run([*compiler,str(f),'-o',str(exe)],check=True,capture_output=True,timeout=10); cmd=[str(exe)]
                        env = None
                        if sys.platform == 'win32' and EXERCISES[l['id']].get('runtime') == 'science':
                            from engine.runner_windows import science_path
                            if science_path():
                                env = dict(os.environ, PYTHONPATH=str(science_path()), MPLBACKEND='Agg',
                                           MPLCONFIGDIR=str(root), OPENBLAS_NUM_THREADS='1')
                        r=subprocess.run(cmd,check=True,capture_output=True,text=True,timeout=30 if env else 5,
                                         cwd=root, env=env, encoding='utf-8')
                        self.assertEqual(normalize(r.stdout),normalize(expected))
if __name__=='__main__': unittest.main(verbosity=2)
