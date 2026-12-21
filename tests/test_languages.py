"""Part 11: isolated adapters, reference cases and study-only guards."""
import sys,unittest,tempfile,time,json,threading,urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app import COURSES,LESSONS,Store,make_server,REVISION
from engine.jobs import EXERCISES,Coding,normalize
from engine.runner import run,LANGS
LIVE={'typescript','go','php','ruby','rust','csharp','kotlin','lua','dart','r'}; PREVIEW=set()
IDS=[i for i,e in EXERCISES.items() if e['language'] in LIVE|PREVIEW]
class LanguageTests(unittest.TestCase):
 def test_content(self):
    self.assertEqual((len(IDS),len(COURSES),len(REVISION)),(568,28,1674))
    for i in IDS:
        e=EXERCISES[i];self.assertEqual(e['language'],LESSONS[i]['language']);self.assertEqual(len(e['hints']),4);self.assertEqual(bool(e.get('study_only')),e['language'] in PREVIEW)
 def test_missing_and_preview(self):
    for lang in PREVIEW:self.assertEqual(run(lang,'anything')['status'],'Unavailable')
    with patch.dict(LANGS,{'ruby':''}):self.assertEqual(run('ruby','puts 1')['status'],'Unavailable')
 def test_references(self):
    cases=[]
    for i in IDS:
        e=EXERCISES[i];l=LESSONS[i];lang=e['language']
        if lang in PREVIEW:continue
        cases.extend([(i,'example',lang,l['example'],'',l['output']),(i,'trace',lang,l['snippet'],'',l['answer'])]);cases.extend((i,'coding',lang,e['solution'],t['input'],t['expected']) for t in e['tests'])
    def check(c):return c,run(c[2],c[3],c[4])
    with ThreadPoolExecutor(max_workers=2) as pool:
        for (i,kind,lang,_,inp,expected),r in pool.map(check,cases):
            with self.subTest(i=i,kind=kind,inp=inp):
                self.assertEqual(r['status'],'OK',r);self.assertEqual(normalize(r['stdout']),normalize(expected));print(i,kind,'PASS',flush=True)
 def test_security(self):
    samples={
     'ruby':'''require 'socket'\n[-> { File.read('/etc/passwd') }, -> { Socket.new(:INET,:STREAM) }, -> { fork{} }].each { |f| begin; f.call; puts 'BAD'; rescue SystemCallError, NotImplementedError; puts 'blocked'; end }''',
     'php':'''<?php echo @file_get_contents('/etc/passwd')===false?"blocked\\n":"BAD\\n"; echo @fsockopen('127.0.0.1',80)===false?"blocked\\n":"BAD\\n";''',
     'typescript':'''for (const f of [()=>require('fs').readFileSync('/etc/passwd'),()=>require('child_process').execFileSync('/bin/true')]){try{f();console.log('BAD')}catch{console.log('blocked')}}''',
     'go':'''package main\nimport ("fmt";"os";"net";"os/exec")\nfunc main(){_,a:=os.ReadFile("/etc/passwd");_,b:=net.Listen("tcp","127.0.0.1:0");c:=exec.Command("/bin/true").Run();for _,e:=range []error{a,b,c}{if e!=nil{fmt.Println("blocked")}else{fmt.Println("BAD")}}}'''}
    for lang,code in samples.items():
        with self.subTest(lang=lang):
            r=run(lang,code);self.assertEqual(r['status'],'OK',r);self.assertEqual(r['stdout'].splitlines(),['blocked']*(2 if lang in ('php','typescript') else 3),r)
 def test_type_error(self):
    r=run('typescript','const n: number="bad"; console.log(n);');self.assertEqual(r['status'],'Compilation Error',r);self.assertIn('TS2322',r['stdout']+r['stderr'])
 def test_http_and_submission(self):
    with tempfile.TemporaryDirectory() as t:
        s=make_server(0,Path(t)/'db');th=threading.Thread(target=s.serve_forever,daemon=True);th.start();base=f'http://127.0.0.1:{s.server_port}'
        try:
            with urllib.request.urlopen(base+'/api/bootstrap') as r:d=json.load(r)
            self.assertEqual(len(d['courses']),28);self.assertFalse(d['coding']['rust-basics'].get('study_only'));self.assertFalse(d['coding']['csharp-basics'].get('study_only'));self.assertFalse(d['coding']['kotlin-basics'].get('study_only'));self.assertNotIn('solution',d['coding']['ruby-basics'])
            c=Coding(Store(Path(t)/'db'));i='ruby-basics';j=c.start(i,'submit',EXERCISES[i]['solution'])['job'];end=time.monotonic()+30
            while time.monotonic()<end:
                p=c.poll(j)
                if p['done']:break
                time.sleep(.05)
            self.assertTrue(p['done']);self.assertEqual(p['result']['status'],'Accepted',p);self.assertEqual(c.state()[i]['solved'],1)
        finally:s.shutdown();s.server_close();th.join()
if __name__=='__main__':unittest.main(verbosity=2)
