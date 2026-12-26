"""Select the Windows desktop backend or the fail-closed Linux sandbox."""
import json, os, shutil, signal, subprocess, sys, tempfile, time, threading, uuid
from pathlib import Path
from .memory import classify_memory
ROOT=Path(__file__).resolve().parent
LANGS={'science':'/usr/bin/python3','python':'/usr/bin/python3','c':'/usr/bin/gcc','cpp':'/usr/bin/g++','javascript':shutil.which('node') or '', 'java':shutil.which('javac') or shutil.which('java') or '', 'sql':'/usr/bin/python3','html':'/usr/bin/python3','css':'/usr/bin/python3'}
# Additional runtimes use explicit adapters; unsupported languages stay disabled.
LANGS.update({k:shutil.which(v) or '' for k,v in {'ruby':'ruby','php':'php','go':'go','typescript':'tsc'}.items()})
LANGS['r']=str(Path(os.environ.get('CQ_R_ROOT','/usr/lib/R'))/'bin/exec/R')
LANGS['csharp']=str(Path(os.environ.get('CQ_MONO_ROOT','/usr'))/'bin/mono-sgen')
if os.environ.get('CQ_PHP_ROOT'): LANGS['php']=str(Path(os.environ['CQ_PHP_ROOT'])/'bin/php8.4')
if os.environ.get('CQ_RUBY_ROOT'): LANGS['ruby']=str(Path(os.environ['CQ_RUBY_ROOT'])/'bin/ruby3.3')
LANGS['kotlin']=shutil.which('java') or ''
LANGS['rust']=str(Path(os.environ.get('CQ_RUST_ROOT','/usr'))/'bin/rustc')
LANGS['dart']=str(Path(os.environ.get('CQ_DART_ROOT','/usr/lib/dart'))/'bin/dartvm')
LANGS['lua']=str(Path(os.environ.get('CQ_LUA_ROOT','/usr'))/'bin/lua5.4')
LANGS['bash']='/usr/bin/bash' if Path('/usr/bin/bash').is_file() else ''
def extra_runtime(language):
    if language=='kotlin':
        java=Path(LANGS[language]).resolve()
        tool=shutil.which('kotlinc')
        default=Path(tool).resolve().parent.parent/'lib' if tool else Path('/opt/kotlinc/lib')
        lib=Path(os.environ.get('CQ_KOTLIN_LIB',default)).resolve()
        if not str(java).startswith('/usr/') or not all((lib/name).is_file() for name in ('kotlin-compiler.jar','kotlin-stdlib.jar','trove4j.jar')):return None
        return {'kotlin_lib':str(lib)}
    if language=='csharp':
        root=Path(LANGS['csharp']).resolve().parent.parent
        if not all((root/'lib/mono/4.5'/name).is_file() for name in ('mcs.exe','mscorlib.dll','System.Core.dll')): return None
        return {'mono_root':str(root)}
    if language=='rust':
        root=Path(LANGS['rust']).resolve().parent.parent
        if not (root/'lib/rustlib').is_dir() or not Path('/usr/bin/gcc').is_file(): return None
        return {'rust_root':str(root)}
    if language=='java':
        p=Path(LANGS[language]).resolve()
        home=p.parent.parent
        if not str(home).startswith('/usr/') or not (home/'bin/java').is_file(): return None
        return {}
    if language=='typescript':
        node=shutil.which('node'); tsc=LANGS[language]
        if not node or not tsc: return None
        compiler=Path(tsc).resolve().parent.parent
        if not (compiler/'lib/tsc.js').is_file(): return None
        return {'node':str(Path(node).resolve()),'typescript':str(compiler)}
    if language=='go':
        p=Path(LANGS[language]).resolve(); root=p.parent.parent
        if not (root/'src').is_dir(): return None
        if not str(root).startswith('/usr/'):
            configured=os.environ.get('GOROOT')
            if not configured or Path(configured).resolve()!=root: return None
            if not (root/'src/runtime').is_dir() or not (root/'pkg/tool').is_dir(): return None
            return {'go_root':'/go-sdk','go_sdk':str(root)}
        return {'go_root':str(root)}
    if language=='php' and os.environ.get('CQ_PHP_ROOT'):
        root=Path(os.environ['CQ_PHP_ROOT']).resolve()
        if (root/'bin/php8.4').resolve()!=Path(LANGS['php']).resolve():return None
        return {'php_root':str(root),'interpreter':'/runtime/php'}
    if language=='ruby' and os.environ.get('CQ_RUBY_ROOT'):
        root=Path(os.environ['CQ_RUBY_ROOT']).resolve()
        if (root/'bin/ruby3.3').resolve()!=Path(LANGS['ruby']).resolve():return None
        return {'ruby_root':str(root),'interpreter':'/runtime/ruby'}
    if language=='r':
        home=Path(LANGS['r']).resolve().parents[2]
        if not all((home/n).exists() for n in ('lib/libR.so','library/base','bin/exec/R')):return None
        return {'r_home':str(home)}
    if language=='dart':
        sdk=Path(LANGS['dart']).resolve().parent.parent
        if not all((sdk/n).exists() for n in ('bin/dartvm','bin/snapshots/kernel-service.dart.snapshot','lib')):return None
        return {'dart_root':str(sdk)}
    if language=='lua':
        path=Path(LANGS['lua']).resolve()
        if not path.is_file():return None
        if str(path)=='/usr/bin/lua5.4':return {'interpreter':str(path)}
        return {'lua_bin':str(path),'interpreter':'/lua54'}
    if language in ('php','ruby'):
        p=Path(LANGS[language]).resolve()
        if not str(p).startswith('/usr/bin/'): return None
        return {'interpreter':str(p)}
    return {}
# Optional scientific packages must be installed by the local operator, never a learner program.
def science_packages():
    candidate=Path(os.environ.get('CQ_SCIENCE_PACKAGES','/usr/lib/python3/dist-packages'))
    if not candidate.is_absolute() or not all((candidate/n/'__init__.py').is_file() for n in ('numpy','pandas','matplotlib','sklearn','scipy')): return None
    return str(candidate.resolve())

def result(status,stderr=''): return dict(status=status,stdout='',stderr=stderr,ms=0,exit_code=None)
def run(language,code,input_text='',cancel=None,*,files=None,entry=None):
    if sys.platform=="win32":
        if os.environ.get('CQ_PUBLIC_MODE','0').strip() in ('1','true','yes'):
            return result('Unavailable','Direct Windows execution is disabled in public mode. Use the isolated Linux namespace sandbox.')
        from . import runner_windows
        return runner_windows.run(language,code,input_text,cancel,files=files,entry=entry)
    if sys.platform!='linux' or not shutil.which('unshare') or not Path('/usr/bin/mount').exists(): return result('Unavailable','Use Linux or a WSL2 distribution with working user/mount/PID/network namespaces and libseccomp.')
    if language not in LANGS or not LANGS[language] or not Path(LANGS[language]).is_file(): return result('Unavailable','Language runtime is missing.')
    if not isinstance(code,str) or len(code.encode())>24000 or not isinstance(input_text,str) or len(input_text.encode())>8000: return result('Invalid Request','Code or input exceeds limit.')
    extra=extra_runtime(language)
    if extra is None: return result('Unavailable','Unsupported runtime layout; see LANGUAGE_SETUP.md.')
    packages=science_packages() if language=='science' else None
    if language=='science' and not packages: return result('Unavailable','Install scientific Python packages; see SCIENCE_SETUP.md.')
    if files is not None:
        from .workshop import validate_files
        try:
            validate_files(files)
            if language not in ('bash','python','c','cpp','javascript','java','typescript') or (language=='typescript' and entry!='main.ts') or entry not in files or (language=='java' and entry!='Main.java'): raise ValueError('Invalid project entry.')
        except (ValueError,TypeError) as e: return result('Invalid Request',str(e))
    if cancel and cancel.is_set(): return result('Cancelled')
    with tempfile.TemporaryDirectory(prefix='cq-jail-') as root:
        cmd=['unshare','--user','--map-root-user','--mount','--net','--pid','--fork','--kill-child',sys.executable,str(ROOT/'sandbox.py'),root]
        try:
            p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'})
            data=json.dumps({'language':language,'code':code,'input':input_text,'runtime':LANGS[language],**extra,**({'science_packages':packages} if packages else {}),**({'files':files,'entry':entry} if files is not None else {})}).encode(); deadline=time.monotonic()+(55 if language in ('go','kotlin') else 20)
            while True:
                try: out,err=p.communicate(data,timeout=.15); break
                except subprocess.TimeoutExpired:
                    data=None
                    if (cancel and cancel.is_set()) or time.monotonic()>deadline:
                        try: os.killpg(p.pid,signal.SIGKILL)
                        except ProcessLookupError: pass
                        p.communicate(); return result('Cancelled' if cancel and cancel.is_set() else 'Time Limit Exceeded')
            if p.returncode: return result('Unavailable','Isolation failed: '+err.decode(errors='replace')[:1000])
            try: return classify_memory(json.loads(out))
            except ValueError: return result('Sandbox Error','Worker returned invalid data: '+err.decode(errors='replace')[:1000])
        except OSError as e: return result('Unavailable',str(e))

def readiness():
    if sys.platform=="win32":
        from . import runner_windows
        return runner_windows.readiness()
    # Runtime paths are detected here; the actual sandbox is verified with a smoke run.
    probe=run('python','print("ready")') if sys.platform=='linux' else result('Unavailable','Native Windows execution is disabled; use WSL2.')
    ready=probe['status']=='OK' and probe['stdout'].strip()=='ready'
    samples={'python':'print(1)','c':'#include <stdio.h>\nint main(){puts("1");}','cpp':'#include <iostream>\nint main(){std::cout<<1;}','javascript':'console.log(1)','java':'public class Main {public static void main(String[] args){System.out.println(1);}}','sql':'SELECT 1;','html':'<p>1</p>','css':'p { color: red; }'}
    samples.update({'r':'cat(1)','dart':'void main(){print(1);}','lua':'print(1)','kotlin':'fun main(){println(1)}','csharp':'class Program {static void Main(){System.Console.WriteLine(1);}}','rust':'fn main(){println!("1");}','ruby':'puts 1','php':'<?php echo 1;','typescript':'const x: number=1; console.log(x);','go':'package main\nimport "fmt"\nfunc main(){fmt.Println(1)}'})
    states={k:ready and run(k,v)['status']=='OK' for k,v in samples.items()}
    states['bash']=ready and run('bash','printf \"1\\n\"')['status']=='OK'

    science=run('science','import numpy,pandas,matplotlib,sklearn; print("science ready")') if ready else result('Unavailable',probe['stderr'])
    science_ready=science['status']=='OK' and science['stdout'].strip()=='science ready'
    return {'ready':ready,'detail':'Isolated runtime smoke tests; unavailable languages are disabled.' if ready else probe['stderr'] or probe['status'],'languages':states,'science':{'ready':science_ready,'detail':'Scientific packages imported in isolation.' if science_ready else (science['stderr'] or science['status'])[:1000]}}
