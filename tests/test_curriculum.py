"""Validate content structure and execute trusted reference material with installed tools.
Do not use this helper to execute learner submissions; those use engine.runner."""
import json, sys, tempfile, subprocess, unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import COURSES, LESSONS, normalize
from engine.jobs import EXERCISES

def validate_one(item):
    ident, label, lang, code, cases=item
    if lang in ('science','kotlin','csharp','rust','typescript','go','php','ruby','lua','dart','r','bash'):
        from engine.runner import run
        for inp,expected in cases:
            r=run(lang,code,inp)
            if r['status']!='OK' or normalize(r['stdout'])!=normalize(expected): raise AssertionError(f'{ident} {label}: {r!r}')
        return f'{ident} {label}: {len(cases)} passed in isolation'
    with tempfile.TemporaryDirectory() as d:
        root=Path(d); ext={'python':'py','c':'c','cpp':'cpp','java':'java','javascript':'js','sql':'sql','html':'html','css':'css'}[lang]; src=root/('Main.java' if lang=='java' else 'main.'+ext); src.write_text(code,encoding='utf-8')
        if lang=='python': cmd=[sys.executable,'-X','utf8',str(src)]
        elif lang=='javascript': cmd=['node',str(src)]
        elif lang=='java':
            javac,java='javac','java'
            if sys.platform=='win32':
                from engine.runner_windows import tools_for
                javac,java=tools_for('java')
                if not javac or not java:raise RuntimeError('A local JDK is required for Java references.')
            subprocess.run([javac,'-proc:none','-encoding','UTF-8',str(src)],check=True,capture_output=True,timeout=30);cmd=[java,'-Dfile.encoding=UTF-8','-cp',str(root),'Main']
        elif lang in ('sql','html','css'): cmd=[sys.executable,'-X','utf8',str(Path(__file__).resolve().parents[1]/'engine/structured.py'),lang,str(src)]
        else:
            compiler=['gcc','-std=gnu17'] if lang=='c' else ['g++','-std=gnu++17']
            if sys.platform=='win32' and lang=='c' and 'tmpfile' in code:
                compiler.extend(['-include',str(Path(__file__).resolve().parents[1]/'engine/windows_stdio.h')])
            exe=root/('main.exe' if sys.platform=='win32' else 'main'); subprocess.run([*compiler,str(src),'-o',str(exe)],check=True,capture_output=True,timeout=30);cmd=[str(exe)]
        for inp,expected in cases:
            r=subprocess.run(cmd,input=inp,text=True,capture_output=True,check=True,timeout=20,cwd=root, encoding='utf-8')
            if normalize(r.stdout)!=normalize(expected): raise AssertionError(f'{ident} {label}: expected {expected!r}, got {r.stdout!r}')
    return f'{ident} {label}: {len(cases)} passed'

def items():
    for ident,l in LESSONS.items():
        e=EXERCISES[ident]; lang=e.get('runtime',e['language'])
        if e.get('study_only'): print(f'{ident}: study preview, runtime verification skipped',flush=True); continue
        yield ident,'example',lang,l['example'],[('',l['output'])]
        yield ident,'trace',lang,l['snippet'],[('',l['answer'])]
        yield ident,'coding',lang,e['solution'],[(t['input'],t['expected']) for t in e['tests']]

class Curriculum(unittest.TestCase):
    def test_structure(self):
        self.assertEqual(set(LESSONS),set(EXERCISES));self.assertEqual(len(LESSONS),sum(len(c['lessons']) for c in COURSES))
        for ident,l in LESSONS.items():
            e=EXERCISES[ident];self.assertEqual(e['language'],l['language']);self.assertEqual(len(e['hints']),4);self.assertTrue(all(e['hints']));self.assertGreaterEqual(len(e['tests']),1);self.assertTrue(e['starter'] and e['solution'] and e['explanation']);self.assertTrue(l['chapter'] and l['level'])
            if l.get('project'): self.assertTrue(l['project']['goal'] and len(l['project']['milestones'])>=3 and l['project']['extensions'])
    def test_references(self):
        with ThreadPoolExecutor(max_workers=4) as pool:
            for line in pool.map(validate_one,items()): print(line,flush=True)
if __name__=='__main__': unittest.main(verbosity=2)
