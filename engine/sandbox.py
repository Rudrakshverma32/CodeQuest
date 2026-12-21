"""Trusted single-job worker, invoked ONLY inside fresh Linux namespaces.
No user code runs before chroot, capability drop, seccomp and resource limits.
"""
import ctypes as C
import errno, json, os, pathlib, resource, shutil, subprocess, sys, tempfile, time
LIB=C.CDLL(None,use_errno=True)
SEC=C.CDLL('libseccomp.so.2',use_errno=True)
SEC.seccomp_init.argtypes=[C.c_uint32]; SEC.seccomp_init.restype=C.c_void_p
SEC.seccomp_syscall_resolve_name.argtypes=[C.c_char_p]; SEC.seccomp_syscall_resolve_name.restype=C.c_int
SEC.seccomp_rule_add.argtypes=[C.c_void_p,C.c_uint32,C.c_int,C.c_uint]; SEC.seccomp_rule_add.restype=C.c_int
SEC.seccomp_load.argtypes=[C.c_void_p]; SEC.seccomp_load.restype=C.c_int
SEC.seccomp_release.argtypes=[C.c_void_p]
class Header(C.Structure): _fields_=[('version',C.c_uint32),('pid',C.c_int)]
class Caps(C.Structure): _fields_=[('effective',C.c_uint32),('permitted',C.c_uint32),('inheritable',C.c_uint32)]
class ArgCmp(C.Structure):
    _fields_=[("arg",C.c_uint),("op",C.c_int),("datum_a",C.c_uint64),("datum_b",C.c_uint64)]
SEC.seccomp_rule_add_array.argtypes=[C.c_void_p,C.c_uint32,C.c_int,C.c_uint,C.POINTER(ArgCmp)]
SEC.seccomp_rule_add_array.restype=C.c_int
def restrict(compile_stage, threaded=False, science=False, go_compile=False, rust_compile=False, mono_job=False,r_job=False):
    # Drop bounding set, all current capabilities and privilege escalation.
    for cap in range(64):
        if LIB.prctl(24,cap,0,0,0)!=0 and C.get_errno()!=errno.EINVAL: raise OSError('capability drop failed')
    if LIB.prctl(38,1,0,0,0)!=0 or LIB.capset(C.byref(Header(0x20080522,0)),C.byref((Caps*2)()))!=0: raise OSError('privilege drop failed')
    resource.setrlimit(resource.RLIMIT_CORE,(0,0)); resource.setrlimit(resource.RLIMIT_NOFILE,(256,256) if r_job else (64,64))
    resource.setrlimit(resource.RLIMIT_CPU,(30,30) if go_compile else (8,8) if compile_stage else (5,6) if science else (2,3))
    memory=(768 if science else 2048 if threaded else 768 if compile_stage else 192)*1024*1024
    resource.setrlimit(resource.RLIMIT_AS,(memory,memory))
    size=32*1024*1024 if go_compile else 8*1024*1024 if compile_stage else 65536
    resource.setrlimit(resource.RLIMIT_FSIZE,(size,size))
    ctx=SEC.seccomp_init(0x7fff0000)
    if not ctx: raise OSError('seccomp init failed')
    blocked='socket socketpair connect bind listen accept accept4 sendto sendmsg sendmmsg recvfrom recvmsg recvmmsg unshare setns mount umount2 pivot_root chroot open_by_handle_at name_to_handle_at ptrace process_vm_readv process_vm_writev bpf perf_event_open userfaultfd io_uring_setup io_uring_enter io_uring_register keyctl add_key request_key reboot kexec_load kexec_file_load init_module finit_module delete_module mknod mknodat kill tkill tgkill pidfd_send_signal pidfd_getfd pidfd_open fsopen fsconfig fsmount move_mount open_tree mount_setattr'.split()
    if mono_job:
        # Mono coordinates its own managed threads during shutdown.
        blocked.remove('tgkill')
        cmp=ArgCmp(0,1,os.getpid(),0)  # SCMP_CMP_NE on thread group ID
        nr=SEC.seccomp_syscall_resolve_name(b'tgkill')
        if nr<0 or SEC.seccomp_rule_add_array(ctx,0x00050000|errno.EPERM,nr,1,C.byref(cmp))!=0:
            raise OSError('thread signal restriction failed')
    if compile_stage and rust_compile:
        # rustc uses a local socket pair to report linker startup errors.
        # Permit AF_UNIX pairs only. Network sockets and connections stay blocked.
        blocked.remove('socketpair')
        blocked.remove('recvfrom')  # read the private linker status channel
        cmp=ArgCmp(0,1,1,0)  # SCMP_CMP_NE, AF_UNIX
        if SEC.seccomp_rule_add_array(ctx,0x00050000|errno.EPERM,SEC.seccomp_syscall_resolve_name(b'socketpair'),1,C.byref(cmp))!=0: raise OSError('socketpair restriction failed')
    if not compile_stage: blocked += ['fork','vfork'] + ([] if threaded else ['clone','clone3'])
    for name in blocked:
        nr=SEC.seccomp_syscall_resolve_name(name.encode())
        if nr>=0 and SEC.seccomp_rule_add(ctx,0x00050000|errno.EPERM,nr,0)!=0: raise OSError('seccomp rule failed: '+name)
    if threaded and not compile_stage:
        # Reject clone without CLONE_THREAD; allow only same-process threads.
        nr=SEC.seccomp_syscall_resolve_name(b'clone3')
        if nr>=0 and SEC.seccomp_rule_add(ctx,0x00050000|errno.ENOSYS,nr,0)!=0: raise OSError('clone3 restriction failed')
        cmp=ArgCmp(0,7,0x10000,0)
        if SEC.seccomp_rule_add_array(ctx,0x00050000|errno.EPERM,SEC.seccomp_syscall_resolve_name(b'clone'),1,C.byref(cmp))!=0: raise OSError('thread restriction failed')
    if SEC.seccomp_load(ctx)!=0: raise OSError('seccomp load failed')
    SEC.seccomp_release(ctx)

def mount(*args): subprocess.run(['/usr/bin/mount',*args],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def execute(cmd, input_text='', compile_stage=False, threaded=False, java_lib='', science=False, go_compile=False, extra_env=None):
    start=time.monotonic()
    with tempfile.TemporaryFile(dir='/work') as out,tempfile.TemporaryFile(dir='/work') as err:
        try:
            p=subprocess.run(cmd,input=input_text.encode(),stdout=out,stderr=err,env={'PATH':'/usr/bin:/bin','HOME':'/work','TMPDIR':'/work','LANG':'C.UTF-8','PYTHONDONTWRITEBYTECODE':'1','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','MPLBACKEND':'Agg','MPLCONFIGDIR':'/work/mpl',**({'LD_LIBRARY_PATH':java_lib} if java_lib else {}),**(extra_env or {})},preexec_fn=lambda:restrict(compile_stage,threaded,science,go_compile,cmd[0].endswith("/rustc"),cmd[0].endswith("/mono-sgen"),cmd[0]=="/R/bin/exec/R"),timeout=45 if go_compile else 12 if compile_stage else 10 if science else 4)
            status='OK' if p.returncode==0 else ('Compilation Error' if compile_stage else 'Runtime Error')
            if p.returncode in (-24,): status='Time Limit Exceeded'
            if p.returncode in (-25,): status='Output Limit Exceeded'
        except subprocess.TimeoutExpired: status='Time Limit Exceeded'; p=None
        out.seek(0); err.seek(0); stdout=out.read(65537); stderr=err.read(65537)
        if not compile_stage and (len(stdout)>=65536 or len(stderr)>=65536): status='Output Limit Exceeded'
        return {'status':status,'stdout':stdout[:65536].decode(errors='replace'),'stderr':stderr[:65536].decode(errors='replace'),'ms':round((time.monotonic()-start)*1000),'exit_code':p.returncode if p else None}

def main():
    # PID 1 in the new PID namespace; fail closed if launched directly.
    if os.getpid()!=1: raise RuntimeError('sandbox must be launched in isolated PID namespace')
    root=pathlib.Path(sys.argv[1]); payload=json.loads(sys.stdin.read()); lang=payload['language']
    mount('--make-rprivate','/'); mount('-t','tmpfs','-o','size=256m,nosuid,nodev' if lang=='go' else 'size=96m,nosuid,nodev','tmpfs',str(root))
    for name in ('usr','bin','lib','lib64'):
        src=pathlib.Path('/'+name); dest=root/name
        if src.is_symlink(): dest.symlink_to(os.readlink(src))
        elif src.is_dir():
            dest.mkdir(); mount('--bind',str(src),str(dest)); mount('-o','remount,bind,ro,nosuid,nodev',str(dest))
    if lang=='go' and 'go_sdk' in payload:
        sdk=pathlib.Path(payload['go_sdk'])
        target=root/'go-sdk'
        target.mkdir()
        (target/'pkg').mkdir()
        for name in ('bin','pkg/tool','pkg/include','src','lib','VERSION','go.env'):
            src=(sdk/name).resolve()
            if not src.exists(): continue
            dst=target/name
            if src.is_dir(): dst.mkdir()
            else: dst.touch()
            mount('--bind',str(src),str(dst))
            mount('-o','remount,bind,ro,nosuid,nodev',str(dst))
    if lang=='php' and 'php_root' in payload:
        sdk=pathlib.Path(payload['php_root'])
        (root/'runtime').mkdir()
        for name,leaf in [('bin/php8.4','php'),('lib/x86_64-linux-gnu/libargon2.so.1','libargon2.so.1')]:
            src=sdk/name
            if not src.is_file(): continue
            dst=root/'runtime'/leaf
            dst.touch()
            mount('--bind',str(src.resolve()),str(dst))
            mount('-o','remount,bind,ro,nosuid,nodev',str(dst))
    if lang=='r':
        dst=root/'R'
        dst.mkdir()
        mount('--bind',payload['r_home'],str(dst))
        mount('-o','remount,bind,ro,nosuid,nodev',str(dst))
        (root/'etc/R').mkdir(parents=True)
        (root/'etc/R/Renviron').touch()
    if lang=='dart':
        (root/'proc').mkdir()
        mount('-t','proc','-o','ro,nosuid,nodev,noexec,hidepid=2,subset=pid','proc',str(root/'proc'))
        dst=root/'dart-sdk'
        dst.mkdir()
        mount('--bind',payload['dart_root'],str(dst))
        mount('-o','remount,bind,ro,nosuid,nodev',str(dst))
    if lang=='lua' and 'lua_bin' in payload:
        dst=root/'lua54'
        dst.touch()
        mount('--bind',payload['lua_bin'],str(dst))
        mount('-o','remount,bind,ro,nosuid,nodev',str(dst))
    if lang=='ruby' and 'ruby_root' in payload:
        sdk=pathlib.Path(payload['ruby_root'])
        (root/'runtime').mkdir()
        for name,leaf in [('bin/ruby3.3','ruby'),('lib/x86_64-linux-gnu/libruby-3.3.so.3.3','libruby-3.3.so.3.3'),('lib/ruby/3.3.0','stdlib'),('lib/x86_64-linux-gnu/ruby/3.3.0','native')]:
            src=(sdk/name).resolve()
            dst=root/'runtime'/leaf
            if src.is_dir(): dst.mkdir()
            else: dst.touch()
            mount('--bind',str(src),str(dst))
            mount('-o','remount,bind,ro,nosuid,nodev',str(dst))
    if lang=='csharp':
        (root/'etc/mono').mkdir(parents=True,exist_ok=True)
        (root/'etc/mono/config').write_text('<configuration><dllmap dll="libc" target="libc.so.6"/><dllmap dll="System.Native" target="$mono_libdir/libmono-native.so"/></configuration>', encoding='utf-8')
        (root/'proc').mkdir()
        mount('-t','proc','-o','ro,nosuid,nodev,noexec,hidepid=2,subset=pid','proc',str(root/'proc'))
        sdk=pathlib.Path(payload['mono_root'])
        mono='/usr'
        if sdk!=pathlib.Path('/usr'):
            mono='/mono'
            for name in ('bin/mono-sgen','lib/mono','lib/libmono-native.so'):
                src=sdk/name
                dst=root/'mono'/name
                dst.parent.mkdir(parents=True,exist_ok=True)
                if src.is_dir(): dst.mkdir()
                else: dst.touch()
                mount('--bind',str(src),str(dst))
                mount('-o','remount,bind,ro,nosuid,nodev',str(dst))
    if lang=='rust':
        # A trusted operator may supply a separate compiler installation.
        sdk=pathlib.Path(payload['rust_root'])
        rust='/usr'
        if sdk!=pathlib.Path('/usr'):
            rust='/rust'
            paths=[sdk/'bin/rustc',sdk/'lib/rustlib',*sdk.glob('lib/*/librustc_driver-*.so'),*sdk.glob('lib/*.so*')]
            for src in paths:
                dst=root/'rust'/src.relative_to(sdk)
                dst.parent.mkdir(parents=True,exist_ok=True)
                if src.is_dir(): dst.mkdir()
                else: dst.touch()
                mount('--bind',str(src),str(dst))
                mount('-o','remount,bind,ro,nosuid,nodev',str(dst))
    if lang=='science':
        # Bind only known scientific package trees, read-only.
        source=pathlib.Path(payload['science_packages']); target=root/'science'; target.mkdir()
        allowed={'numpy','pandas','matplotlib','sklearn','scipy','dateutil','pytz','tzdata','six','packaging','cycler','kiwisolver','contourpy','pil','pyparsing','fonttools','joblib','cloudpickle','threadpoolctl','pillow','python_dateutil','scikit_learn','mpl_toolkits'}
        for item in source.iterdir():
            name=item.name; key=name.lower().split('-')[0].split('.')[0]
            if key not in allowed or item.is_symlink(): continue
            if not (item.is_dir() or item.is_file()): continue
            dst=target/name
            if item.is_dir(): dst.mkdir()
            else: dst.touch()
            mount('--bind',str(item),str(dst)); mount('-o','remount,bind,ro,nosuid,nodev',str(dst))
    if lang in ('javascript','java','kotlin'):
        (root/'runtime').mkdir()
        if lang=='javascript':
            target=root/'runtime/node'; target.touch(); mount('--bind',payload['runtime'],str(target)); mount('-o','remount,bind,ro,nosuid,nodev',str(target))
        else:
            java_home=pathlib.Path(payload['runtime']).resolve().parent.parent
            # Only the JDK configuration directory, not all of host /etc.
            conf=java_home/'conf'
            for link in conf.rglob('*'):
                if link.is_symlink():
                    src=link.resolve(); dst=root/str(src).lstrip('/')
                    if src.is_file() and not dst.exists():
                        dst.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(src,dst)
            (root/'runtime/java-home').symlink_to(str(java_home))
    if lang=='kotlin':
        jars=pathlib.Path(payload['kotlin_lib'])
        target=root/'runtime/kotlin'
        target.mkdir()
        for jar in jars.glob('*.jar'):
            if not jar.is_file():continue
            dest=target/jar.name
            dest.touch()
            mount('--bind',str(jar.resolve()),str(dest))
            mount('-o','remount,bind,ro,nosuid,nodev,noexec',str(dest))
    if lang=='typescript':
        (root/'runtime').mkdir(); target=root/'runtime/node'; target.touch(); mount('--bind',payload['node'],str(target)); mount('-o','remount,bind,ro,nosuid,nodev',str(target))
        target=root/'runtime/typescript'; target.mkdir(); mount('--bind',payload['typescript'],str(target)); mount('-o','remount,bind,ro,nosuid,nodev',str(target))
    if lang in ('sql','html','css'):

        (root/'runtime').mkdir(); shutil.copyfile(pathlib.Path(__file__).with_name('structured.py'),root/'runtime/structured.py')
    (root/'dev').mkdir(); (root/'dev/null').touch(); mount('--bind','/dev/null',str(root/'dev/null'))
    (root/'work').mkdir(); (root/'tmp').symlink_to('work')
    # Keep the shared tmpfs quota but only allow writes on the /work mount.
    work = str(root/'work')
    mount('--bind', work, work)
    mount('-o', 'remount,bind,ro,nosuid,nodev', str(root))
    if not os.statvfs(root).f_flag & os.ST_RDONLY or os.statvfs(work).f_flag & os.ST_RDONLY:
        raise RuntimeError('Could not enforce sandbox filesystem permissions')
    os.chroot(root); os.chdir('/work')
    # All source and outputs live on a size-limited private tmpfs.
    ext={'kotlin':'kt','csharp':'cs','rust':'rs','science':'py','python':'py','c':'c','cpp':'cpp','javascript':'js','java':'java','sql':'sql','html':'html','css':'css','r':'R','dart':'dart','lua':'lua','ruby':'rb','php':'php','go':'go','typescript':'ts','bash':'sh'}[lang]; source='Main.java' if lang=='java' else 'main.'+ext
    files=payload.get('files')
    if files is not None:
        source='/work/'+payload['entry']
        for name,text in files.items():
            dest=pathlib.Path('/work')/name; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(text,encoding='utf-8')
    else: pathlib.Path(source).write_text(payload['code'],encoding='utf-8')
    if lang in ('javascript','typescript'):
        node=['/runtime/node','--jitless','--no-expose-wasm','--max-old-space-size='+('64' if lang=='javascript' else '128'),'--v8-pool-size=1']
        # Some Node builds reject the separate WASM flag. Probe trusted code
        # under the same restrictions before starting any submitted program.
        probe=['-e','if(typeof WebAssembly!=="undefined") process.exit(1)']
        check=execute(node+probe,threaded=True)
        if check['exit_code']==9 and 'bad option: --no-expose-wasm' in check['stderr']:
            node.remove('--no-expose-wasm')
            check=execute(node+probe,threaded=True)
        if check['status']!='OK':
            print(json.dumps(check));return
    if lang=='science': cmd=['/usr/bin/python3','-I','-B','-c','import sys,runpy; sys.path.insert(0,"/science"); runpy.run_path("/work/main.py",run_name="__main__")']
    elif lang=='python': cmd=['/usr/bin/python3','-I','-B',source] if files is None else ['/usr/bin/python3','-I','-B','-c','import runpy,sys,os; p=sys.argv[1]; sys.argv=[p]; sys.path[:0]=[os.path.dirname(p),"/work"]; runpy.run_path(p,run_name="__main__")',source]
    elif lang=='javascript': cmd=node+[source]
    elif lang=='bash': cmd=['/usr/bin/bash','--noprofile','--norc',source]
    elif lang=='r':
        env={'R_HOME':'/R','LD_LIBRARY_PATH':'/R/lib:/usr/lib/x86_64-linux-gnu/blas:/usr/lib/x86_64-linux-gnu/lapack','R_DEFAULT_PACKAGES':'NULL','EDITOR':'vi','R_ENABLE_JIT':'0','R_LIBS_SITE':'/R/library'}
        print(json.dumps(execute(['/R/bin/exec/R','--vanilla','--slave','--no-readline','--file='+source],payload.get('input',''),extra_env=env)));return
    elif lang=='dart': cmd=['/dart-sdk/bin/dartvm','--old_gen_heap_size=128',source]
    elif lang=='lua': cmd=[payload['interpreter'],'-E',source]
    elif lang=='ruby':
        env={'LD_LIBRARY_PATH':'/runtime','RUBYLIB':'/runtime/stdlib:/runtime/native'} if 'ruby_root' in payload else {}
        print(json.dumps(execute([payload['interpreter'],'--disable-gems','-EUTF-8',source],payload.get('input',''),extra_env=env)));return
    elif lang=='php':
        env={'LD_LIBRARY_PATH':'/runtime'} if 'php_root' in payload else {}
        print(json.dumps(execute([payload['interpreter'],'-n',source],payload.get('input',''),extra_env=env)));return
    elif lang=='typescript':
        # Compile the entry and its local imports with fixed strict options.
        pathlib.Path('/work/console.d.ts').write_text('declare const console: { log(...args: unknown[]): void }; declare function require(name: string): any;', encoding='utf-8')
        comp=execute([*node,'/runtime/typescript/lib/tsc.js','--strict','--skipLibCheck','--target','ES2020','--module','commonjs','--lib','ES2020','--noEmitOnError','--rootDir','/work','--outDir','/work/out',source,'/work/console.d.ts'],compile_stage=True,threaded=True)
        if comp['status']!='OK': print(json.dumps(comp)); return
        cmd=[*node,'/work/out/main.js']
    elif lang=='csharp':
        runtime=mono+'/bin/mono-sgen'
        lib=mono+'/lib/mono/4.5'
        env={'MONO_CONFIG':'/etc/mono/config','MONO_CFG_DIR':'/etc','MONO_PATH':lib,'MONO_DISABLE_SHM':'1','MONO_THREADS_SUSPEND':'coop'}
        comp=execute([runtime,lib+'/mcs.exe','-noconfig','-nostdlib','-langversion:7.2','-r:'+lib+'/mscorlib.dll','-r:'+lib+'/System.dll','-r:'+lib+'/System.Core.dll','-out:/work/main.exe','/work/main.cs'],compile_stage=True,threaded=True,extra_env=env)
        if comp['status']!='OK': print(json.dumps(comp)); return
        print(json.dumps(execute([runtime,'/work/main.exe'],payload.get('input',''),threaded=True,extra_env=env))); return
    elif lang=='rust':
        comp=execute([rust+'/bin/rustc','--edition=2021','-C','linker=/usr/bin/gcc','--sysroot',rust,'-C','codegen-units=1','-C','strip=debuginfo',source,'-o','/work/program'],compile_stage=True,threaded=True,extra_env={'LD_LIBRARY_PATH':rust+'/lib:'+rust+'/lib/x86_64-linux-gnu'})
        if comp['status']!='OK': print(json.dumps(comp)); return
        cmd=['/work/program']
    elif lang=='go':
        go_root=payload['go_root']; env={'GOROOT':go_root,'GOCACHE':'/work/cache','GOPATH':'/work/gopath','GOTELEMETRY':'off','GOENV':'off','GOTOOLCHAIN':'local','GO111MODULE':'off','GOPROXY':'off','GOSUMDB':'off','CGO_ENABLED':'0','GOMAXPROCS':'2'}
        comp=execute([go_root+'/bin/go','build','-p','2','-o','/work/program',source],compile_stage=True,threaded=True,go_compile=True,extra_env=env)
        if comp['status']!='OK': print(json.dumps(comp)); return
        cmd=['/work/program']
    elif lang=='kotlin':
        java=str(java_home/'bin/java')
        flags=['-XX:ActiveProcessorCount=1','-XX:+UseSerialGC','-XX:TieredStopAtLevel=1','-XX:ReservedCodeCacheSize=48m','-XX:CompressedClassSpaceSize=64m','-Dfile.encoding=UTF-8','-Duser.home=/work','-Djava.io.tmpdir=/work','-Djava.awt.headless=true','-XX:-UsePerfData']
        stdlib='/runtime/kotlin/kotlin-stdlib.jar'
        compiler=[java,*flags,'-Xmx320m','-cp','/runtime/kotlin/*','org.jetbrains.kotlin.cli.jvm.K2JVMCompiler','-no-stdlib','-no-reflect','-classpath',stdlib,'-jvm-target','17','-d','/work',source]
        comp=execute(compiler,compile_stage=True,threaded=True,go_compile=True,java_lib=str(java_home/'lib'))
        if comp['status']!='OK':print(json.dumps(comp));return
        cmd=[java,*flags,'-Xmx64m','-cp','/work:'+stdlib,'MainKt']
    elif lang=='java':
        flags=['-XX:ActiveProcessorCount=1','-XX:+UseSerialGC','-Xmx64m','-XX:ReservedCodeCacheSize=32m','-XX:CompressedClassSpaceSize=32m','-Xss256k']
        # Some modular OpenJDK installations omit the javac launcher but include jdk.compiler.
        # Both launch paths run the same compiler inside the unchanged sandbox restrictions.
        javac=java_home/'bin/javac'
        compiler=[str(javac),*['-J'+f for f in flags]] if javac.is_file() else [str(java_home/'bin/java'),*flags,'-m','jdk.compiler/com.sun.tools.javac.Main']
        sources=[source] if files is None else ['/work/'+n for n in sorted(files) if n.endswith('.java')]
        comp=execute([*compiler,'-proc:none','-encoding','UTF-8','-d','/work',*sources],compile_stage=True,threaded=True,java_lib=str(java_home/'lib'))
        if comp['status']!='OK': print(json.dumps(comp)); return
        cmd=[str(java_home/'bin/java'),*flags,'-cp','/work','Main']
    elif lang in ('sql','html','css'): cmd=['/usr/bin/python3','-I','-B','/runtime/structured.py',lang,source]
    else:
        comp=execute(['/usr/bin/gcc' if lang=='c' else '/usr/bin/g++','-std=c17' if lang=='c' else '-std=c++17','-O0',*([source] if files is None else ['/work/'+n for n in sorted(files) if n.endswith('.c' if lang=='c' else '.cpp')]),'-o','/work/program'],compile_stage=True)
        if comp['status']!='OK': print(json.dumps(comp)); return
        cmd=['/work/program']
    print(json.dumps(execute(cmd,payload.get('input',''),threaded=lang in ('dart','kotlin','rust','javascript','java','science','typescript','go'),science=lang=='science',java_lib=str(java_home/'lib') if lang in ('java','kotlin') else '')))
if __name__=='__main__':
    try: main()
    except Exception as e: print(json.dumps({'status':'Sandbox Error','stdout':'','stderr':str(e),'ms':0,'exit_code':None}))
