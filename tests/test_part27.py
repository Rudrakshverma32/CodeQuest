"""Complete SQL path references, capstone, and progress/judge verification."""
import json,sys,tempfile,unittest,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from engine.version import VERSION
from app import COURSES, LESSONS, REVISION, Store, public_courses
from engine.jobs import EXERCISES, Coding, normalize
from engine.runner import run
from engine.workshop import TEMPLATES, Workshop,pack_zip,unpack_zip
C=next(c for c in COURSES if c['id']=='sql')
IDS=json.loads((ROOT/'tests/part27_ids.json').read_text(encoding='utf-8'))
def check(item):
    i,kind,lang,code,inp,expected=item
    r=run(lang,code,inp)
    if r['status']!='OK' or normalize(r['stdout'])!=normalize(expected):raise AssertionError((i,kind,inp,expected,r))
    return i,kind
class Part27(unittest.TestCase):
    def test_curriculum(self):
        self.assertEqual(len(C['lessons']),100);self.assertEqual(len(IDS),96)
        self.assertEqual(C['curriculum_status'],'core_path_complete')
        self.assertEqual({c['id'] for c in COURSES if c.get('curriculum_status')=='core_path_complete'},{'c','cpp','python','dsa','java','html','css','javascript','typescript','sql','dbms','backend-web','os','software-engineering','bash','go','rust','csharp','kotlin','php','ruby','lua','dart','r','data-science','machine-learning','deep-learning','applied-ai'})
        self.assertEqual(len(COURSES),28)
        self.assertEqual({l['id'] for l in C['lessons']},{r['id'] for r in REVISION if r['course']=='sql'})
        self.assertEqual({l['level'] for l in C['lessons']},{'Beginner','Intermediate','Advanced','Expert'})
        for i in IDS:
            self.assertGreaterEqual(len(EXERCISES[i]['tests']),3);self.assertTrue(LESSONS[i]['objectives'])
        self.assertNotIn('answer',next(c for c in public_courses() if c['id']=='sql')['lessons'][0])
    def test_all_sql_references(self):
        items=[]
        for l in C['lessons']:
            i=l['id'];e=EXERCISES[i]
            items.extend([(i,'example',l['language'],l['example'],'',l['output']),(i,'trace',l['language'],l['snippet'],'',l['answer'])])
            items.extend((i,'coding',e['language'],e['solution'],t['input'],t['expected']) for t in e['tests'])
        failures=[]
        with ThreadPoolExecutor(max_workers=5) as pool:
            futures=[pool.submit(check,x) for x in items]
            for item,future in zip(items,futures):
                try:print(*future.result(),'PASS',flush=True)
                except Exception as exc:failures.append(str(exc));print('FAIL',exc,flush=True)
        self.assertFalse(failures,'\n'.join(failures));print('TOTAL VERIFIED',len(items),flush=True)
    def test_progress_and_judge(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'db';s=Store(p)
            for i in ('c-hello','cpp-hello','py-hello','dsa-complexity','java-print'):self.assertTrue(s.action(i,'submit',LESSONS[i]['answer'])['correct'])
            i='sql-store';s.action(i,'notes','SQL mastery')
            c=Coding(s)
            for code,expected in [('SELECT 0','Wrong Answer'),(EXERCISES[i]['solution'],'Accepted')]:
                j=c.start(i,'submit',code)['job'];end=time.monotonic()+90
                while time.monotonic()<end:
                    res=c.poll(j)
                    if res['done']:break
                    time.sleep(.05)
                self.assertTrue(res['done']);self.assertEqual(res['result']['status'],expected,res)
            self.assertEqual(Coding(Store(p)).state()[i]['solved'],1)
            for old in ('c-hello','cpp-hello','py-hello','dsa-complexity','java-print'):self.assertEqual(Store(p).state()[old]['solved'],1)
            self.assertEqual(Store(p).state()[i]['notes'],'SQL mastery')
    def test_edits(self):
        for mode in ('Edit A','Edit B','Edit C'):
            before=run('sql','SELECT sku,qty FROM inventory ORDER BY sku',mode[-1])['stdout']
            rollback=run('sql','BEGIN; DELETE FROM inventory; ROLLBACK;',mode)
            self.assertEqual(rollback['stdout'],before)
            self.assertEqual(run('sql','DELETE FROM inventory;',mode)['stdout'],'')
            self.assertEqual(run('sql','SELECT sku,qty FROM inventory ORDER BY sku',mode[-1])['stdout'],before)
        for src in ['UPDATE students SET score=1','DELETE FROM orders','DROP TABLE inventory','BEGIN; DELETE FROM inventory;', "INSERT INTO inventory VALUES ('X',-1)","UPDATE inventory SET qty=101", "PRAGMA database_list"]:
            self.assertEqual(run('sql',src,'Edit A')['status'],'Runtime Error',src)
    def test_totals(self):
        check(('net','reconciliation','sql',EXERCISES['sql-reconcile']['solution'],'','6646 | 1300 | 5346'))
        check(('ledger','transfer','sql',EXERCISES['sql-transfer']['solution'],'Edit A','L | 2\nM | 5\nS | 0'))
        for mode in ('','B','C'):
            result=run('sql',EXERCISES['sql-store']['solution'],mode)
            self.assertEqual(result['status'],'OK')
            v=sum(int(r.split(' | ')[2]) for r in result['stdout'].splitlines())
            self.assertEqual(v,int(run('sql',EXERCISES['sql-reconcile']['solution'],mode)['stdout'].split(' | ')[2]))
    def test_capstone(self):
        files=TEMPLATES['sql-threadly']
        self.assertEqual(unpack_zip(pack_zip(files)),files)
        with tempfile.TemporaryDirectory() as t:
            ws=Workshop(Store(Path(t)/'db'))
            r=ws.execute({'files':files,'entry':'main.py','input':''})
            self.assertEqual(r['status'],'OK',r)
            self.assertIn('PASS',r['stdout'])
    def test_sql_workshop_http(self):
        import threading,urllib.request
        from app import make_server
        with tempfile.TemporaryDirectory() as t:
            server=make_server(0,Path(t)/'db')
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            base=f'http://127.0.0.1:{server.server_port}'
            def req(path,body=None):
                q=urllib.request.Request(base+path,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'})
                with urllib.request.urlopen(q,timeout=30) as r:return json.load(r)
            try:
                self.assertEqual(req('/api/health')['version'],VERSION)
                p=req('/api/workshop/action',{'action':'create','name':'SQL via HTTP','template':'sql-threadly'})
                self.assertIn('main.py',p['files'])
                z=req('/api/workshop/action',{'action':'export','id':p['id']})
                self.assertEqual(unpack_zip(z['zip']),p['files'])
            finally:server.shutdown();server.server_close();thread.join()
if __name__=='__main__':unittest.main(verbosity=2)
