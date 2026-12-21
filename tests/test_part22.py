"""Complete Java path references, capstone, and progress/judge verification."""
import json,sys,tempfile,unittest,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from engine.version import VERSION
from app import COURSES, LESSONS, REVISION, Store, public_courses
from engine.jobs import EXERCISES, Coding, normalize
from engine.runner import run
from engine.workshop import TEMPLATES, Workshop,pack_zip,unpack_zip
C=next(c for c in COURSES if c['id']=='java')
IDS=json.loads((ROOT/'tests/part22_ids.json').read_text(encoding='utf-8'))
def check(item):
    i,kind,lang,code,inp,expected=item
    r=run(lang,code,inp)
    if r['status']!='OK' or normalize(r['stdout'])!=normalize(expected):raise AssertionError((i,kind,inp,expected,r))
    return i,kind
class Part22(unittest.TestCase):
    def test_curriculum(self):
        self.assertEqual(len(C['lessons']),66);self.assertEqual(len(IDS),60)
        self.assertEqual(C['curriculum_status'],'core_path_complete')
        self.assertEqual({c['id'] for c in COURSES if c.get('curriculum_status')=='core_path_complete'},{'c','cpp','python','dsa','java','html','css','javascript','typescript','sql','dbms','backend-web','os','software-engineering','bash','go','rust','csharp','kotlin','php','ruby','lua','dart','r','data-science','machine-learning','deep-learning','applied-ai'})
        self.assertEqual(len(COURSES),28)
        self.assertEqual({l['id'] for l in C['lessons']},{r['id'] for r in REVISION if r['course']=='java'})
        self.assertEqual({l['level'] for l in C['lessons']},{'Beginner','Intermediate','Advanced','Expert'})
        for i in IDS:
            self.assertGreaterEqual(len(EXERCISES[i]['tests']),3);self.assertTrue(LESSONS[i]['objectives'])
        self.assertNotIn('answer',next(c for c in public_courses() if c['id']=='java')['lessons'][0])
    def test_all_java_references(self):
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
            i='java-sealed';s.action(i,'notes','Java mastery')
            c=Coding(s)
            for code,expected in [('public class Main{public static void main(String[] a){System.out.println(0);}}','Wrong Answer'),(EXERCISES[i]['solution'],'Accepted')]:
                j=c.start(i,'submit',code)['job'];end=time.monotonic()+30
                while time.monotonic()<end:
                    res=c.poll(j)
                    if res['done']:break
                    time.sleep(.05)
                self.assertTrue(res['done']);self.assertEqual(res['result']['status'],expected,res)
            self.assertEqual(Coding(Store(p)).state()[i]['solved'],1)
            for old in ('c-hello','cpp-hello','py-hello','dsa-complexity','java-print'):self.assertEqual(Store(p).state()[old]['solved'],1)
            self.assertEqual(Store(p).state()[i]['notes'],'Java mastery')
    def test_capstone(self):
        files=TEMPLATES['java-inventory'];self.assertEqual(unpack_zip(pack_zip(files)),files)
        cases=[
            ('TEST\nQ\n','PASS'),
            ('A 2 pen 5 150\nA 1 book 3 500\nS 2 2\nT\nL\nQ\n','OK\nOK\nOK 300\n6 300\n1 book 3 500\n2 pen 3 150'),
            ('A 1 x 5 50\nA 1 y 3 90\nS 1 6\nS 9 3\nA 2 x -1 2\nR 1 2\nT\nL\nQ\n','OK\nINVALID\nINVALID\nINVALID\nINVALID\nOK\n7 0\n1 x 7 50'),
            ('A 1 max 10000 1000000\nS 1 10000\nT\n'+'X'*200+'\nR 1 1\nT\nQ\n','OK\nOK 10000000000\n0 10000000000\nINVALID\nOK\n1 10000000000')]
        with tempfile.TemporaryDirectory() as t:
            ws=Workshop(Store(Path(t)/'db'))
            for inp,expected in cases:
                r=ws.execute({'files':files,'entry':'Main.java','input':inp})
                self.assertEqual(r['status'],'OK',r);self.assertEqual(normalize(r['stdout']),expected,r)
            with self.assertRaises(ValueError):ws.execute({'files':files,'entry':'Product.java','input':''})
            r=run('java','public class Main{ public static void main(String[] args){}}',files={'Nested/Main.java':'public class Main{}'},entry='Nested/Main.java')
            self.assertEqual(r['status'],'Invalid Request')
    def test_multifile_restrictions(self):
        source="""import java.nio.file.*;import java.net.*;public class Main{
        public static void main(String[] a)throws Exception{
        System.out.println(Helper.value());
        for(String p:new String[]{"/etc/passwd","/proc/1/environ","/home"})
        System.out.println(Files.exists(Path.of(p))?"BAD":"blocked");
        try{new ProcessBuilder("/usr/bin/python3","-c","print(1)").start();System.out.println("BAD");}catch(Exception e){System.out.println("blocked");}
        try{new Socket("127.0.0.1",80);System.out.println("BAD");}catch(Throwable e){System.out.println("blocked");}
        }}"""
        files={'Main.java':source,'Helper.java':'public class Helper{static int value(){return 42;}}'}
        r=run('java',source,files=files,entry='Main.java')
        self.assertEqual(r['status'],'OK',r);self.assertEqual(r['stdout'].splitlines(),['42']+['blocked']*5,r)
        r=run('java',source,files={'Main.java':source,'Helper.java':'public class Helper{this is not Java}'},entry='Main.java')
        self.assertEqual(r['status'],'Compilation Error',r)
    def test_java_workshop_http(self):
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
                p=req('/api/workshop/action',{'action':'create','name':'Java via HTTP','template':'java-inventory'})
                self.assertIn('Main.java',p['files'])
                r=req('/api/workshop/run',{'files':p['files'],'entry':'Main.java','input':'TEST\nQ\n'})
                self.assertEqual(r['status'],'OK',r);self.assertEqual(normalize(r['stdout']),'PASS',r)
                z=req('/api/workshop/action',{'action':'export','id':p['id']})
                self.assertEqual(unpack_zip(z['zip']),p['files'])
            finally:server.shutdown();server.server_close();thread.join()
if __name__=='__main__':unittest.main(verbosity=2)
