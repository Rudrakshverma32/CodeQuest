import base64, io, json, tempfile, threading, unittest, urllib.request, zipfile, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import Store, make_server
from engine.workshop import Workshop,TEMPLATES,validate_files,pack_zip,unpack_zip
from engine.runner import run

class WorkshopTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.store=Store(Path(self.temp.name)/'data.db'); self.ws=Workshop(self.store)
    def test_persistence_versions(self):
        p=self.ws.change({'action':'create','name':'Test','template':'python'}); ident=p['id']
        self.assertEqual(len(self.ws.listing()['projects']),1)
        self.ws.change({'action':'snapshot','id':ident,'rev':p['rev']})
        files={**p['files'],'src/notes.txt':'test'}; updated=self.ws.change({'action':'save','id':ident,'rev':p['rev'],'name':'Updated','files':files})
        self.assertEqual(updated['rev'],2); self.assertEqual(Workshop(self.store).get(ident)['files'],files)
        with self.assertRaises(ValueError): self.ws.change({'action':'save','id':ident,'rev':1,'name':'Stale','files':files})
        restored=self.ws.change({'action':'restore','id':ident,'rev':2,'version':updated['versions'][0]['id']}); self.assertEqual(restored['files'],p['files']); self.assertEqual(restored['name'],'Test')
        copy=self.ws.change({'action':'duplicate','id':ident,'name':'Copy'});self.assertNotEqual(copy['id'],ident)
        self.ws.change({'action':'delete','id':ident,'rev':restored['rev']}); self.assertEqual(len(self.ws.listing()['projects']),1)
        with self.assertRaises(ValueError): self.ws.get(ident)
    def test_history_cap(self):
        p=self.ws.create('History',{'main.py':'print(1)'})
        for _ in range(12): self.ws.change({'action':'snapshot','id':p['id'],'rev':1})
        self.assertEqual(len(self.ws.get(p['id'])['versions']),10)
    def test_zip_roundtrip_and_rejection(self):
        files={'main.py':'print("नमस्ते")','src/helper.py':'pass'}; self.assertEqual(unpack_zip(pack_zip(files)),files)
        for path in ('../oops.py','/root.py','C:\\file.py','bad.exe','CON.py','folder/../main.py'):
            with self.subTest(path=path):
                buf=io.BytesIO()
                with zipfile.ZipFile(buf,'w') as z:z.writestr(path,'x')
                with self.assertRaises(ValueError):unpack_zip(base64.b64encode(buf.getvalue()).decode())
        for files in ({'X.py':'x','x.py':'x'},{'x.py':'x','x.py/y.py':'y'},{'x.py':'x'*24001},{'x.py':'\x00'}):
            with self.assertRaises(ValueError):validate_files(files)
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,'w') as z:
            entry=zipfile.ZipInfo('link.py');entry.create_system=3;entry.external_attr=0o120777<<16;z.writestr(entry,'/etc/passwd')
        with self.assertRaises(ValueError):unpack_zip(base64.b64encode(buf.getvalue()).decode())
    def test_templates_real_execution(self):
        for template,entry,input_text,expected in [('python','main.py','Rudraksh\n','Hello, Rudraksh'),('c','main.c','','5'),('cpp','main.cpp','','5'),('javascript','main.js','','Hello, Quest'),('budget','main.py','10 20 30\n','Total: 60; Count: 3')]:
            with self.subTest(template=template):
                r=self.ws.execute({'files':TEMPLATES[template],'entry':entry,'input':input_text});self.assertEqual(r['status'],'OK',r);self.assertEqual(r['stdout'].strip(),expected)
    def test_isolation_and_validation(self):
        for code in ('open("/etc/passwd").read()','import socket; socket.socket()'):
            r=self.ws.execute({'files':{'main.py':code,'src/helper.py':'pass'},'entry':'main.py'});self.assertEqual(r['status'],'Runtime Error',r)
        with self.assertRaises(ValueError): self.ws.execute({'files':{'main.py':'pass'},'entry':'../main.py'})
        r=self.ws.execute({'files':{'main.py':'while True: pass'},'entry':'main.py'});self.assertEqual(r['status'],'Time Limit Exceeded',r)
    def test_stop_project(self):
        from engine.jobs import Coding
        import time
        store=Store(Path(self.temp.name)/'queue.db')
        queue=Coding(store)
        execute=Workshop(store).prepare({'files':{'main.py':'while True: pass'},'entry':'main.py'})
        job=queue.enqueue(lambda j: execute(j['cancel']))['job']
        time.sleep(.35)
        queue.poll(job,True)
        for _ in range(200):
            state=queue.poll(job)
            if state['done']:
                break
            time.sleep(.025)
        self.assertEqual(state['result']['status'],'Cancelled')

    def test_real_http(self):
        s=make_server(0,Path(self.temp.name)/'http.db');t=threading.Thread(target=s.serve_forever,daemon=True);t.start();self.addCleanup(t.join);self.addCleanup(s.server_close);self.addCleanup(s.shutdown)
        url=f'http://127.0.0.1:{s.server_port}'
        def api(path,p=None):
            req=urllib.request.Request(url+path,data=json.dumps(p).encode() if p is not None else None,headers={'Content-Type':'application/json'});return json.load(urllib.request.urlopen(req,timeout=25))
        p=api('/api/workshop/action',{'action':'create','name':'Via HTTP','template':'c'});self.assertEqual(api('/api/workshop')['projects'][0]['id'],p['id']);self.assertEqual(api('/api/workshop/run',{'files':p['files'],'entry':'main.c'})['stdout'].strip(),'5');data=api('/api/workshop/action',{'action':'export','id':p['id']});q=api('/api/workshop/action',{'action':'import','name':'Import','zip':data['zip']});self.assertEqual(q['files'],p['files'])
if __name__=='__main__':unittest.main(verbosity=2)
