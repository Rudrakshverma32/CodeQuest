"""Native desktop runner for trusted code only. No shell or HTTP approval."""
import importlib.util, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from .runner import result
HERE=Path(__file__).resolve().parent
PORTABLE = HERE.parent / 'runtimes'
TOOLS={'python':(), 'html':(), 'sql':(), 'css':(), 'c':('gcc',),'cpp':('g++',),
       'javascript':('node',),'java':('javac','java'),'go':('go',),'rust':('rustc',),
       'ruby':('ruby',),'php':('php',),'lua':('lua',),'r':('Rscript',),'dart':('dart',),
       'csharp':('csc',),'typescript':('node','tsc'),'kotlin':('java','kotlinc'),'bash':('bash',)}
EXT=dict(python='py',science='py',c='c',cpp='cpp',javascript='js',typescript='ts',java='java',
         kotlin='kt',rust='rs',ruby='rb',r='R',csharp='cs',bash='sh')
STRUCT={'html','css','sql'}

OPT_IN = "Windows execution is off. Set CQ_WINDOWS_RUNNER=1 before launch for trusted local code only."
WARNING = "Trusted local code only. Programs can access your files and network."
HINTS = {
    'c': 'MinGW-w64 GCC — install via MSYS2 (`pacman -S mingw-w64-ucrt-x86_64-gcc`) or place in `runtimes/mingw64/bin`.',
    'cpp': 'MinGW-w64 G++ — install via MSYS2 (`pacman -S mingw-w64-ucrt-x86_64-gcc`) or place in `runtimes/mingw64/bin`.',
    'javascript': 'Node.js — install via `winget install OpenJS.NodeJS.LTS` or place `node.exe` in `runtimes/node`.',
    'typescript': 'Node.js and TypeScript (tsc) — install Node.js and `npm install -g typescript`, or place in `runtimes/typescript`.',
    'java': 'JDK 21 (javac + java) — run `py -3.13 tools/portable.py jdk` or `winget install EclipseAdoptium.Temurin.21.JDK`.',
    'go': 'Go 1.20+ — run `py -3.13 tools/portable.py go` or `winget install GoLang.Go`.',
    'rust': 'Rust (rustc) — run `py -3.13 tools/portable.py rustc` or `winget install Rustlang.Rustup`.',
    'ruby': 'Ruby 3.3+ — run `py -3.13 tools/portable.py ruby` or `winget install RubyInstallerTeam.Ruby`.',
    'php': 'PHP 8.2+ — run `py -3.13 tools/portable.py php` or `winget install PHP.PHP`.',
    'lua': 'Lua 5.4 — run `py -3.13 tools/portable.py lua` (requires GCC) or install Lua for Windows.',
    'r': 'R (Rscript) — run `py -3.13 tools/portable.py Rscript` or `winget install RProject.R`.',
    'dart': 'Dart 3 SDK — run `py -3.13 tools/portable.py dart` or `winget install Google.DartSDK`.',
    'csharp': 'C# compiler (csc) — included with Windows .NET Framework 4.x or Mono (`winget install Mono.Mono`).',
    'bash': 'MSYS2 Bash or Git Bash — install via `winget install Git.Git` or `winget install MSYS2.MSYS2`.',
    'kotlin': 'Kotlin and a JDK — run `py -3.13 tools/portable.py jdk kotlin`.',
    'science': 'NumPy, pandas, matplotlib, scikit-learn and SciPy — run `py -3.13 tools/portable.py science` or `pip install numpy pandas matplotlib scikit-learn scipy`.',
}
OVERRIDES = {'Rscript': 'CQ_R_ROOT', 'ruby': 'CQ_RUBY_ROOT', 'php': 'CQ_PHP_ROOT',
             'rustc': 'CQ_RUST_ROOT', 'dart': 'CQ_DART_ROOT', 'lua': 'CQ_LUA_ROOT',
             'csc': 'CQ_MONO_ROOT'}


def enabled():
    return sys.platform == 'win32' and os.environ.get('CQ_WINDOWS_RUNNER') == '1'


def direct_mode():
    """Local CLI opt-in that skips per-run Tkinter modals while keeping Job Object limits."""
    return enabled() and os.environ.get('CQ_WINDOWS_NO_PROMPT') == '1'


def search_dirs(name):
    root = os.environ.get(OVERRIDES.get(name, 'CQ_' + name.upper() + '_ROOT'))
    if root:
        if name == 'Rscript':
            yield Path(root) / 'bin/x64'
        yield Path(root) / 'bin'
        yield Path(root)
        return
    if name in ('java', 'javac') and os.environ.get('JAVA_HOME'):
        yield Path(os.environ['JAVA_HOME']) / 'bin'
    # Optional portable installations alongside the application.
    family = {'java':'jdk', 'javac':'jdk', 'gcc':'mingw64', 'g++':'mingw64', 'kotlinc':'kotlin'}
    directory = PORTABLE / family.get(name, name)
    if name == 'Rscript':
        yield directory / 'bin/x64'
    yield directory / 'bin'
    yield directory
    for part in os.get_exec_path():
        if part and Path(part).is_absolute():
            yield Path(part)
    programs = Path(os.environ.get('ProgramFiles', 'C:/Program Files'))
    if name in ('gcc', 'g++'):
        for directory in ('C:/msys64/ucrt64/bin', 'C:/msys64/mingw64/bin', 'C:/mingw64/bin'):
            yield Path(directory)
    elif name == 'node':
        yield programs / 'nodejs'
        yield Path.home() / 'AppData/Local/Programs/nodejs'
    elif name in ('java','javac'):
        for vendor in ('Java', 'Eclipse Adoptium', 'Microsoft', 'Zulu'):
            for jdk in sorted((programs / vendor).glob('jdk*'), reverse=True):
                yield jdk / 'bin'
    elif name == 'csc':
        yield Path(os.environ.get('SystemRoot','C:/Windows')) / 'Microsoft.NET/Framework64/v4.0.30319'
    elif name == 'bash':
        yield Path('C:/msys64/usr/bin')
        yield programs / 'Git/usr/bin'
    elif name == 'tsc':
        yield Path.home() / 'AppData/Roaming/npm'


def binary(name):
    if name == 'python':
        # The launcher already selected Python 3.10+ via py -3 or python.
        return sys.executable
    for directory in dict.fromkeys(search_dirs(name)):
        if not directory.is_absolute():
            continue
        for ext in (('.cmd', '.bat', '.exe') if name in ('tsc','kotlinc') else ('.exe',)):
            candidate = directory / (name + ext)
            if not candidate.is_file():
                continue
            if name == 'bash' and 'system32' in str(candidate).lower():
                continue
            path = shutil.which(str(candidate))
            if path:
                return str(Path(path).resolve())
    return None


def jscompiler():
    shim = binary('tsc')
    folders = [PORTABLE / 'typescript']
    if shim:
        folder = Path(shim).parent
        folders.extend([folder / 'node_modules/typescript', folder.parent])
    for base in (Path.home() / 'AppData/Local/Programs', Path(os.environ.get('ProgramFiles', 'C:/Program Files'))):
        editor = base / 'Microsoft VS Code'
        for install in [editor, *sorted(editor.glob('??????????'), key=lambda p: p.stat().st_mtime, reverse=True)]:
            folders.append(install / 'resources/app/extensions/node_modules/typescript')
    for folder in folders:
        for filename in ('bin/tsc', 'lib/tsc.js', 'lib/typescript.js'):
            candidate = folder / filename
            if candidate.is_file():
                return str(candidate)
    return None


def kotlin_lib():
    root = os.environ.get('CQ_KOTLIN_LIB')
    compiler = binary('kotlinc')
    folder = Path(root) if root else Path(compiler).parent.parent / 'lib' if compiler else None
    if folder and folder.is_absolute() and (folder / 'kotlin-compiler.jar').is_file():
        return folder


def tools_for(lang):
    if lang in STRUCT or lang in ('python','science'):
        return [sys.executable]
    if lang == 'typescript':
        return [binary('node'), jscompiler()]
    if lang == 'kotlin':
        return [binary('java'), kotlin_lib()]
    if lang == 'java':
        javac = binary('javac')
        java = Path(javac).with_name('java.exe') if javac else None
        return [javac, str(java) if java and java.is_file() else None]
    if lang == 'dart':
        dart = binary('dart')
        vm = Path(dart).with_name('dartvm.exe') if dart else None
        return [dart, str(vm) if vm and vm.is_file() else dart]
    return [binary(x) for x in TOOLS[lang]]


def science_path():
    if os.environ.get('CQ_SCIENCE_PACKAGES'):
        return Path(os.environ['CQ_SCIENCE_PACKAGES'])
    if (PORTABLE/'science').is_dir():
        return PORTABLE/'science'


def unavailable(lang, tools):
    if not enabled():
        return OPT_IN
    if lang not in STRUCT and not direct_mode() and importlib.util.find_spec('tkinter') is None:
        return 'Enable Tcl/Tk in Python for desktop approval.'
    if lang == 'science':
        packages = science_path()
        for name in ('numpy','pandas','matplotlib','sklearn','scipy'):
            if packages:
                if not packages.is_absolute() or not (packages/name/'__init__.py').is_file():
                    return 'Provide ' + HINTS[lang] + ' in CQ_SCIENCE_PACKAGES.'
            elif importlib.util.find_spec(name) is None:
                return 'Provide ' + HINTS[lang] + '.'
    if not all(tools):
        return 'Provide ' + HINTS.get(lang, ' / '.join(TOOLS.get(lang, (lang,)))) + ' locally and restart CodeQuest.'
    return ''


def readiness():
    reasons = {lang: unavailable(lang, tools_for(lang)) for lang in (*TOOLS, 'science')}
    states = {k: not reason for k, reason in reasons.items()}
    detail = (
        'Local Windows execution active (Job Object CPU/memory/process/time limits; no filesystem/network isolation).'
        if direct_mode() else WARNING if enabled() else OPT_IN
    )
    return dict(native=True, enabled=enabled(), direct=direct_mode(), ready=any(states.values()), languages=states,
                detail=detail, hints=reasons,
                science=dict(ready=states['science'], detail=reasons['science'] or 'Scientific packages detected.'))


def approve(lang, files, stdin, work, cancel):
    # The trusted desktop prompt needs UI access. No submission runs in it.
    request = dict(language=lang, files=files,
                   input='CodeQuest grading cases' if getattr(cancel,'grading',False) else stdin)
    with tempfile.TemporaryFile() as source:
        source.write(json.dumps(request).encode('utf-8'))
        source.seek(0)
        with subprocess.Popen([sys.executable, '-I', str(HERE/'approve_windows.py')],
                              stdin=source, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              cwd=work, close_fds=True, creationflags=subprocess.CREATE_NO_WINDOW) as p:
            deadline = time.monotonic() + 130
            while p.poll() is None:
                if (cancel and cancel.is_set()) or time.monotonic() >= deadline:
                    p.kill()
                    return result('Cancelled')
                time.sleep(.05)
            if p.returncode == 2:
                return result('Cancelled')
            if p.returncode:
                return result('Unavailable', 'Desktop approval failed. Check Python Tcl/Tk.')
    return None


def tsc_command(node, script):
    if Path(script).name == 'typescript.js':
        return [node, '-e', 'const ts=require(process.argv[1]);ts.executeCommandLine(ts.sys,()=>{},process.argv.slice(2))', script]
    return [node, script]


def commands(lang, entry, files, work, tools):
    py = [sys.executable, '-X', 'utf8', '-B']
    if lang in STRUCT:
        return None, py + ['-I', str(HERE/'structured.py'), lang, entry]
    if lang in ('python','science'):
        return None, py + [entry]
    compiler = tools[0]
    exe = str(work/'program.exe')
    if lang in ('c','cpp'):
        standard = 'c17' if lang == 'c' else 'c++17'
        sources = [n for n in files if n.endswith('.'+lang)]
        extra = ['-include',str(HERE/'windows_stdio.h')] if lang=='c' and any('tmpfile' in files[n] for n in sources) else []
        return [compiler, '-std='+standard, *extra, *sources, '-o', exe, '-lm'], [exe]
    if lang == 'java':
        sources = [n for n in files if n.endswith('.java')]
        return ([compiler,'-J-Xmx512m','-proc:none','-encoding','UTF-8',*sources],
                [tools[1],'-Xmx128m','-Dfile.encoding=UTF-8','-Dstdout.encoding=UTF-8','-Dstderr.encoding=UTF-8','-Dstdin.encoding=UTF-8','-cp','.','Main'])
    if lang == 'go':
        cache = Path(compiler).parent.parent/'cq-stdlib'
        if (cache/'imports.txt').is_file():
            index = (cache/'imports.txt').read_text(encoding='utf-8')
            (work/'imports.txt').write_text(index.replace('@CACHE@',str(cache)),encoding='utf-8')
            return [compiler,'tool','compile','-p','main','-pack','-importcfg','imports.txt',
                    '-o','main.a',entry],[exe]
        return [compiler,'build','-p','2','-o',exe,entry],[exe]
    if lang == 'dart':
        # Keep compiler startup and its subprocesses out of the one-process
        # execution job. The VM reads the same kernel file for every case.
        return ([compiler,'--disable-analytics','compile','kernel','--no-link-platform',
                 entry,'-o','program.dill'], [tools[1],'program.dill'])
    if lang == 'rust':
        return [compiler,'--edition=2021',entry,'-o',exe],[exe]
    if lang == 'csharp':
        # Legacy .NET Framework uses the machine code page for redirected
        # console streams. Keep learner source intact and load it in UTF-8.
        (work/'host.cs').write_text("""
using System;
using System.IO;
using System.Reflection;
using System.Text;
class Utf8Host {
    static int Main() {
        var utf8 = new UTF8Encoding(false);
        Console.SetIn(new StreamReader(Console.OpenStandardInput(), utf8));
        Console.SetOut(new StreamWriter(Console.OpenStandardOutput(), utf8) { AutoFlush = true });
        Console.SetError(new StreamWriter(Console.OpenStandardError(), utf8) { AutoFlush = true });
        var main = Assembly.LoadFrom("program.exe").EntryPoint;
        var args = main.GetParameters().Length == 0 ? null : new object[] { new string[0] };
        object rc = main.Invoke(null, args);
        return rc is int ? (int)rc : Environment.ExitCode;
    }
}
""", encoding='utf-8')
        return [compiler,'/nologo','/codepage:65001','/out:program.exe',entry],[str(work/'host.exe')]
    if lang == 'kotlin':
        return [compiler,'-cp',str(tools[1]/'*'),'org.jetbrains.kotlin.cli.jvm.K2JVMCompiler',entry,'-include-runtime','-d','app.jar'],[compiler,'-Xmx128m','-Dfile.encoding=UTF-8','-Dstdout.encoding=UTF-8','-Dstderr.encoding=UTF-8','-Dstdin.encoding=UTF-8','-jar','app.jar']
    if lang == 'typescript':
        if 'cqglobals.d.ts' in (n.lower() for n in files):
            raise ValueError('cqglobals.d.ts is reserved for TypeScript declarations.')
        (work/'cqglobals.d.ts').write_text('declare const console: { log(...args: unknown[]): void }; declare function require(name: string): any;',encoding='utf-8')
        build = tsc_command(*tools)
        return build+['--strict','--skipLibCheck','--target','ES2020','--module','commonjs','--lib','ES2020','--outDir','out',entry,'cqglobals.d.ts'],[compiler,'out/main.js']
    if lang == 'bash':
        return None, [compiler, '--noprofile', '--norc', entry]
    if lang == 'r':
        return None, [compiler, '--vanilla', entry]
    return None, [compiler,entry]


def run(language, code, input_text='', cancel=None, *, files=None, entry=None):
    lang = language
    if not isinstance(lang,str) or lang not in TOOLS and lang != 'science':
        return result('Unavailable', 'No Windows toolchain configured for this language.')
    if not enabled():
        return result('Unavailable', OPT_IN)
    if cancel and cancel.is_set():
        return result('Cancelled')
    try:
        if (not isinstance(code,str) or not isinstance(input_text,str)
                or len(code.encode()) > 24000 or len(input_text.encode()) > 8000):
            raise ValueError('Invalid source or input size.')
        if files is not None:
            from .workshop import validate_files
            files = validate_files(files)
            if (lang not in ('python','javascript','typescript','c','cpp','java','bash')
                    or not isinstance(entry,str) or entry not in files
                    or (lang == 'java' and entry != 'Main.java')
                    or (lang == 'typescript' and entry != 'main.ts')):
                raise ValueError('Invalid project entry.')
        else:
            entry = 'Main.java' if lang == 'java' else 'main.'+EXT.get(lang,lang)
            files = {entry:code}
        tools = tools_for(lang)
        reason = unavailable(lang, tools)
        if reason:
            return result('Unavailable', reason)
        from .windows_job import invoke
        with tempfile.TemporaryDirectory(prefix='cq-win-') as folder:
            work = Path(folder)
            approval = (lang, entry, tuple(files.items()))
            if lang not in STRUCT and not direct_mode() and getattr(cancel,'desktop_approved',None) != approval:
                blocked = approve(lang,files,input_text,work,cancel)
                if blocked:
                    return blocked
                if cancel is not None and getattr(cancel,'grading',False):
                    cancel.desktop_approved = approval
            for name,source in files.items():
                path = work/name
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(source.encode('utf-8'))
            build, cmd = commands(lang,entry,files,work,tools)
            paths = [Path(tools[0]).parent]
            if lang == 'rust' and binary('gcc'):
                paths.append(Path(binary('gcc')).parent)
            # Reuse only this submission's immutable compiler output. Each
            # case still runs in a new directory and a new restricted job.
            artifact = {'go':'program.exe', 'rust':'program.exe', 'kotlin':'app.jar',
                        'dart':'program.dill'}.get(lang)
            cacheable = artifact and getattr(cancel,'grading',False)
            cached = getattr(cancel,'compiled_program',None) if cacheable else None
            if cached and cached[0] == approval:
                (work/artifact).write_bytes(cached[1])
            elif build:
                built = invoke(build,work,'',cancel,paths=paths,building=True)
                if lang == 'go' and build[1] == 'tool':
                    if built['status'] == 'OK':
                        link = [tools[0],'tool','link','-importcfg','imports.txt','-o',cmd[0],'main.a']
                        built = invoke(link,work,'',cancel,paths=paths,building=True)
                    elif built['status'] == 'Compilation Error' and 'could not import' in built['stdout']:
                        built = invoke([tools[0],'build','-p','2','-o',cmd[0],entry],work,'',cancel,
                                       paths=paths,building=True)
                if built['status'] != 'OK':
                    return built
                if cacheable and (work/artifact).stat().st_size <= 16*1024*1024:
                    cancel.compiled_program = (approval,(work/artifact).read_bytes())
                if lang == 'csharp':
                    host = invoke([tools[0],'/nologo','/out:host.exe','host.cs'],work,'',cancel,
                                  paths=paths,building=True)
                    if host['status'] != 'OK':
                        return host
            if cancel and cancel.is_set():
                return result('Cancelled')
            science = lang == 'science'
            return invoke(cmd,work,input_text,cancel,paths=paths,science=science,
                          packages=science_path() if science else None)
    except ValueError as exc:
        return result('Invalid Request',str(exc))
    except (OSError,subprocess.SubprocessError) as exc:
        return result('Sandbox Error', str(exc))
