import sys,unittest,tempfile,time,threading,json,urllib.request
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine.runner import run,readiness
from engine.jobs import Coding,EXERCISES
from app import Store,make_server
class Part5(unittest.TestCase):
    def test_readiness(self):
        states=readiness()['languages'];self.assertTrue(all(states[k] for k in ('python','c','cpp','java','javascript','sql','html','css')),states)
    def test_js_restrictions(self):
        code="""const fs=require('node:fs');const cp=require('node:child_process');
for(const p of ['/etc/passwd','/proc/1/environ','/home']){try{fs.statSync(p);console.log('BAD')}catch(e){console.log('blocked')}}
try{cp.execFileSync('/usr/bin/python3',['-c','print(1)']);console.log('BAD')}catch(e){console.log('blocked')}
const s=require('node:net').connect(80,'127.0.0.1');s.on('error',()=>console.log('blocked'));"""
        r=run('javascript',code);self.assertEqual(r['status'],'OK',r);self.assertEqual(r['stdout'].splitlines(),['blocked']*5,r)
        self.assertEqual(run('javascript','while(true){}')['status'],'Time Limit Exceeded')
        self.assertEqual(run('javascript','const =')['status'],'Runtime Error')
    def test_java_restrictions(self):
        code='''import java.nio.file.*; import java.net.*; public class Main {public static void main(String[] args) {for(String p:new String[]{"/etc/passwd","/proc/1/environ","/home"}){System.out.println(Files.exists(Path.of(p))?"BAD":"blocked");}try{new ProcessBuilder("/usr/bin/python3","-c","print(1)").start();System.out.println("BAD");}catch(Exception e){System.out.println("blocked");}try{new Socket("127.0.0.1",80);System.out.println("BAD");}catch(Throwable e){System.out.println("blocked");}}}'''
        r=run('java',code);self.assertEqual(r['status'],'OK',r);self.assertEqual(r['stdout'].splitlines(),['blocked']*5,r)
        self.assertEqual(run('java','public class Main {x}')['status'],'Compilation Error')
        self.assertEqual(run('java','public class Main {public static void main(String[] args){while(true){}}}')['status'],'Time Limit Exceeded')
    def test_sql_restrictions(self):
        for code in ['DROP TABLE students','ATTACH DATABASE "/tmp/test" AS x','PRAGMA database_list','SELECT load_extension(\'x\')','SELECT 1; SELECT 2;','UPDATE students SET score=0']:
            with self.subTest(code=code):self.assertEqual(run('sql',code)['status'],'Runtime Error')
        self.assertEqual(run('sql','SELECT COUNT(*) FROM students')['stdout'].strip(),'4')
    def test_structural_checks(self):
        self.assertEqual(run('html','<h1>X</h1><script>alert(1)</script>')['stdout'].strip(),'Tags: h1\nText: X')
        self.assertEqual(run('css','p { color: red; }')['stdout'].strip(),'p => color: red')
        self.assertEqual(run('css','p {broken}')['status'],'Runtime Error')
    def test_job_and_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'db'; c=Coding(Store(path))
            for i in ('java-arithmetic','js-arrays','sql-group','html-list','css-box'):
                j=c.start(i,'submit',EXERCISES[i]['solution'])['job']; deadline=time.monotonic()+60
                while time.monotonic()<deadline:
                    p=c.poll(j)
                    if p['done']:break
                    time.sleep(.05)
                self.assertTrue(p['done']);self.assertEqual(p['result']['status'],'Accepted',p)
                self.assertEqual(c.change(i,'hint')['hints'],1)
                self.assertEqual(Coding(Store(path)).state()[i]['solved'],1)
if __name__=='__main__':unittest.main(verbosity=2)
