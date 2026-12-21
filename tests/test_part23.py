"""Complete HTML path references, capstone, and progress/judge verification."""
import json,sys,tempfile,unittest,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from engine.version import VERSION
from app import COURSES, LESSONS, REVISION, Store, public_courses
from engine.jobs import EXERCISES, Coding, normalize
from engine.runner import run
from engine.workshop import TEMPLATES, Workshop,pack_zip,unpack_zip
C=next(c for c in COURSES if c['id']=='html')
IDS=json.loads((ROOT/'tests/part23_ids.json').read_text(encoding='utf-8'))
def check(item):
    i,kind,lang,code,inp,expected=item
    r=run(lang,code,inp)
    if r['status']!='OK' or normalize(r['stdout'])!=normalize(expected):raise AssertionError((i,kind,inp,expected,r))
    return i,kind
class Part23(unittest.TestCase):
    def test_curriculum(self):
        self.assertEqual(len(C['lessons']),54);self.assertEqual(len(IDS),50)
        self.assertEqual(C['curriculum_status'],'core_path_complete')
        self.assertEqual({c['id'] for c in COURSES if c.get('curriculum_status')=='core_path_complete'},{'c','cpp','python','dsa','java','html','css','javascript','typescript','sql','dbms','backend-web','os','software-engineering','bash','go','rust','csharp','kotlin','php','ruby','lua','dart','r','data-science','machine-learning','deep-learning','applied-ai'})
        self.assertEqual(len(COURSES),28)
        self.assertEqual({l['id'] for l in C['lessons']},{r['id'] for r in REVISION if r['course']=='html'})
        self.assertEqual({l['level'] for l in C['lessons']},{'Beginner','Intermediate','Advanced','Expert'})
        for i in IDS:
            self.assertGreaterEqual(len(EXERCISES[i]['tests']),3);self.assertTrue(LESSONS[i]['objectives'])
        self.assertNotIn('answer',next(c for c in public_courses() if c['id']=='html')['lessons'][0])
    def test_all_html_references(self):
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
            i='html-form';s.action(i,'notes','HTML mastery')
            c=Coding(s)
            for code,expected in [('<form><label for="wrong">Quantity</label><input id="qty" name="qty" type="number" min="1" required><button type="submit">Add</button></form>','Wrong Answer'),(EXERCISES[i]['solution'],'Accepted')]:
                j=c.start(i,'submit',code)['job'];end=time.monotonic()+30
                while time.monotonic()<end:
                    res=c.poll(j)
                    if res['done']:break
                    time.sleep(.05)
                self.assertTrue(res['done']);self.assertEqual(res['result']['status'],expected,res)
            self.assertEqual(Coding(Store(p)).state()[i]['solved'],1)
            for old in ('c-hello','cpp-hello','py-hello','dsa-complexity','java-print'):self.assertEqual(Store(p).state()[old]['solved'],1)
            self.assertEqual(Store(p).state()[i]['notes'],'HTML mastery')
    def test_node(self):
        check(('wasm','visibility','javascript','console.log(typeof WebAssembly)','','undefined'))
    def test_capstone(self):
        from engine.structured import Outline
        files=TEMPLATES['html-campus']
        self.assertEqual(unpack_zip(pack_zip(files)),files)
        pages={}
        for name in ('index.html','schedule.html'):
            p=Outline();p.feed(files[name]);p.close();p.report('Structure');pages[name]=p
            self.assertEqual(sum(t=='main' for t,a in p.attributes),1)
        for name,p in pages.items():
            for tag,a in p.attributes:
                if tag=='label':self.assertIn(a['for'],{b['id'] for t,b in p.attributes if t=='input'})
                if 'href' in a:
                    dest,_,fragment=a['href'].partition('#')
                    self.assertIn(dest or name,files)
                    if fragment:self.assertIn(fragment,pages[dest or name].ids)
    def test_mutations(self):
        from engine.structured import Outline
        def parse(code):
            p=Outline();p.feed(code);p.close();return p.report('Structure'),p.report('Attributes')
        for i,a,b,k in [('form','for="qty"','for="x"',1),('form','min="1"','min="0"',1),('alternatives',' alt=""','',1),('document','<!doctype html>','',0),('semantic','</header><main><p>Browse</p></main>','<main><p>Browse</p></main></header>',0)]:
            src=EXERCISES['html-'+i]['solution']
            self.assertNotEqual(parse(src)[k],parse(src.replace(a,b))[k])
        self.assertEqual(parse('<input id="a" required>'),parse('<INPUT required="required" id="a" />'))
        for bad in ['<p><b></p></b>','<p>','<input id="x" id="x">','<input id="x"><input id="x">']:
            with self.assertRaises(ValueError):parse(bad)
    def test_html_workshop_http(self):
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
                p=req('/api/workshop/action',{'action':'create','name':'HTML via HTTP','template':'html-campus'})
                self.assertIn('index.html',p['files'])
                z=req('/api/workshop/action',{'action':'export','id':p['id']})
                self.assertEqual(unpack_zip(z['zip']),p['files'])
            finally:server.shutdown();server.server_close();thread.join()
if __name__=='__main__':unittest.main(verbosity=2)
