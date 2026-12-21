"""Compile trusted course sources together as independent modules. Execute emitted JS in the existing isolated runner."""
import sys,json,tempfile,subprocess,shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from engine.jobs import EXERCISES, normalize
from engine.runner import run
from app import COURSES
course=next(c for c in COURSES if c['id']=='typescript')
def test(item):
    name,src,inp,expected=item
    r=run('javascript',src,inp)
    if r['status']!='OK' or normalize(r['stdout'])!=normalize(expected):return ('FAIL',name,inp,expected,r)
    return ('PASS',name)
with tempfile.TemporaryDirectory() as d:
    root=Path(d);cases=[]
    for l in course['lessons']:
        e=EXERCISES[l['id']]
        for role,src,checks in [('example',l['example'],[('',l['output'])]),('trace',l['snippet'],[('',l['answer'])]),('lab',e['solution'],[(t['input'],t['expected']) for t in e['tests']])]:
            name=l['id']+'-'+role
            (root/(name+'.ts')).write_text(src,encoding='utf8')
            cases.extend((name,i,o) for i,o in checks)
    (root/'globals.d.ts').write_text('declare const console: { log(...args: unknown[]): void }; declare function require(name: string): any;', encoding='utf-8')
    cfg=dict(strict=True,skipLibCheck=True,target='ES2020',module='commonjs',lib=['ES2020'],moduleDetection='force',noEmitOnError=True,outDir='out')
    (root/'tsconfig.json').write_text(json.dumps({'compilerOptions':cfg,'include':['*.ts']}), encoding='utf-8')
    compiler = [shutil.which('tsc')]
    if sys.platform == 'win32':
        from engine.runner_windows import tools_for, tsc_command
        compiler = tsc_command(*tools_for('typescript'))
    subprocess.run([*compiler,'-p','.'],check=True,cwd=d)
    print('Strict compilation passed',len(list((root/'out').glob('*.js'))),'modules',flush=True)
    items=[(n,(root/'out'/(n+'.js')).read_text(encoding='utf8'),i,o) for n,i,o in cases]
    failed=0
    # Limit simultaneous Node startups on Windows. Each process still has
    # the normal runner deadline and each case must pass on its first try.
    with ThreadPoolExecutor(max_workers=2 if sys.platform == 'win32' else 4) as pool:
        for r in pool.map(test,items):
            print(*r,flush=True);failed+=r[0]!='PASS'
    print('Verified',len(items)-failed,'of',len(items));sys.exit(int(failed>0))
