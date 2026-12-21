"""Fetch optional pinned Windows tools only on an explicit command, never at startup."""
import argparse
import compileall
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1] / 'runtimes'
# Vendor archives and SHA-256 values. Keep licenses in each extracted tree.
PACKAGES = {
    'jdk': ('https://cdn.azul.com/zulu/bin/zulu21.54.201-ca-jdk21.0.13.1-win_x64.zip',
            '14e7a0395df4f09b508d50aa65a858650d59eb8d2221df57b4742d0830f3a3a0', 'zulu21.54.201-ca-jdk21.0.13.1-win_x64'),
    'php': ('https://downloads.php.net/~windows/releases/archives/php-8.6.1-Win32-vs18-x64.zip',
            'b58fccc4c81ef0e147a8e25f737a37911febdb8ace76408d3f0c867d849256a6', '.'),
    'go': ('https://dl.google.com/go/go1.27.5.windows-amd64.zip',
           'd32fac0b088b92c35df5c230fd5e8a71f3b68c5196c5c53dd349cbcb989e1847', 'go'),
    'dart': ('https://storage.googleapis.com/dart-archive/channels/stable/release/3.14.4/sdk/dartsdk-windows-x64-release.zip',
             'b57628aae2e7c0a98c158365fab4d1dd48be9c1000aae15913d3d577c7bee7f2', 'dart-sdk'),
    'kotlin': ('https://github.com/JetBrains/kotlin/releases/download/v2.5.0/kotlin-compiler-2.5.0.zip',
               'eed3e0c994d7588d27f74e80c5623a97118006d78ed2c5bb756af97903815a27', 'kotlinc'),
    'ruby': ('https://github.com/oneclick/rubyinstaller2/releases/download/RubyInstaller-4.0.10-1/rubyinstaller-4.0.10-1-x64.7z',
             '0d8f693bb4027378d2c92c285c0bb405f9825623bfbf2caad0d52acabbd4978c', 'rubyinstaller-4.0.10-1-x64'),
    'lua': ('https://www.lua.org/ftp/lua-5.4.8.tar.gz',
            '4f18ddae154e793e46eeab727c59ef1c0c0c2b744e7b94219710d76f530629ae', 'lua-5.4.8'),
    'rustc': ('https://static.rust-lang.org/dist/2026-11-27/rustc-1.100.1-x86_64-pc-windows-gnu.tar.xz',
              'd22d212fae56034ed225dc690816add8c5c66e79ef9b1bf2099487abec7a7e35',
              'rustc-1.100.1-x86_64-pc-windows-gnu/rustc'),
    'rust-std': ('https://static.rust-lang.org/dist/2026-11-27/rust-std-1.100.1-x86_64-pc-windows-gnu.tar.xz',
                 '3a0f58898d137dd68c8cfc3533989914420d7f4135cde62fbefec2d9a83058d6',
                 'rust-std-1.100.1-x86_64-pc-windows-gnu/rust-std-x86_64-pc-windows-gnu'),
    'innounp': ('https://raw.githubusercontent.com/jrathlev/InnoUnpacker-Windows-GUI/refs/heads/master/innounp-2/bin/innounp-2.zip',
                'd987918fa192bd05c775492be3f49b73cba526d74102c6bf7d81839c6ca445fa', '.'),
    'Rscript': ('https://cloud.r-project.org/bin/windows/base/old/4.6.2/R-4.6.2-win.exe',
                'b0b0053baa1963b6d8a28c9642d50107ef9ce2f41c8b9a90e952846c8918b38a', '{app}'),
}


def prepare_go(sdk):
    """Precompile only the standard packages used by this course."""
    cache = sdk / 'cq-stdlib'
    cache.mkdir(exist_ok=True)
    env = dict(os.environ, GOPROXY='off', GOENV='off', GO111MODULE='off',
               GOTOOLCHAIN='local', GOCACHE=str(cache), CGO_ENABLED='0',
               GOMAXPROCS='2', TEMP=str(cache), TMP=str(cache))
    packages = ('fmt os errors context sort strconv strings sync encoding/json bufio '
                'math io unicode reflect time bytes slices maps regexp runtime').split()
    index = subprocess.check_output([
        str(sdk/'bin/go.exe'), 'list', '-export', '-deps', '-f',
        '{{if .Export}}packagefile {{.ImportPath}}={{.Export}}{{end}}', *packages
    ], env=env, cwd=sdk)
    (cache/'imports.txt').write_text(index.decode().replace(str(cache),'@CACHE@'),
                                    encoding='utf-8', newline='\n')


def prepare_science(packages):
    # Workers run with -B, so build the trusted libraries' bytecode here.
    if not compileall.compile_dir(str(packages), quiet=1, workers=1):
        raise RuntimeError('Scientific Python package preparation failed')
    # A first Matplotlib import can spend longer than a job scanning Windows
    # fonts. Generate only the font index, without running learner code.
    env = dict(os.environ, MPLBACKEND='Agg', MPLCONFIGDIR=str(packages/'cq-fonts'),
               OPENBLAS_NUM_THREADS='1')
    subprocess.run([sys.executable, '-I', '-B', '-c',
                    'import sys;sys.path.insert(0,sys.argv[1]);import matplotlib.font_manager',
                    str(packages)], check=True, env=env, cwd=packages)


def fetch(name):
    dest = ROOT / name
    if dest.exists():
        if name == 'go' and not (dest/'cq-stdlib/imports.txt').exists():
            prepare_go(dest)
        if name == 'science':
            prepare_science(dest)
        print('Already present', dest, flush=True)
        return
    if name == 'science':
        if sys.version_info[:2] != (3, 13):
            raise RuntimeError('Run this optional wheel setup with py -3.13.')
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            pip = [sys.executable, '-m', 'pip', '--isolated', 'install',
                   '--no-cache-dir', '--disable-pip-version-check', '--no-compile',
                   '--require-hashes', '--only-binary=:all:', '--target', str(Path(tmp)/'science'),
                   '-r', str(Path(__file__).with_name('windows-science.txt'))]
            wheels = ROOT/'.tmp/wheels'
            if wheels.is_dir():
                pip.extend(['--no-index', '--find-links', str(wheels)])
            subprocess.run(pip, check=True, env={**os.environ, 'TEMP':tmp, 'TMP':tmp})
            (Path(tmp)/'science').rename(dest)
        prepare_science(dest)
        return
    if name == 'Rscript':
        fetch('innounp')
    if name == 'rustc':
        fetch('rust-std')
    url, digest, folder = PACKAGES[name]
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        archive = Path(tmp) / url.split('/')[-1]
        print('Downloading', name, flush=True)
        with urllib.request.urlopen(url, timeout=480) as response, archive.open('xb') as output:
            shutil.copyfileobj(response, output, 1024 * 1024)
        sha = hashlib.sha256()
        with archive.open('rb') as source:
            for block in iter(lambda: source.read(1024 * 1024), b''):
                sha.update(block)
        if sha.hexdigest() != digest:
            raise ValueError(f'{name} failed SHA-256 verification')
        unpacked = Path(tmp) / 'unpacked'
        unpacked.mkdir()
        if archive.suffix == '.zip':
            with zipfile.ZipFile(archive) as package:
                package.extractall(unpacked)
        elif name == 'Rscript':
            # Only unpack the installer payload. Never run the R installer.
            subprocess.run([str(ROOT/'innounp/innounp.exe'), '-x', '-y', str(archive)],
                           cwd=unpacked, check=True, stdout=subprocess.DEVNULL)
        else:
            subprocess.run(['tar.exe', '-xf', str(archive), '-C', str(unpacked)], check=True)
        if name == 'lua':
            src = unpacked / folder / 'src'
            sources = [f.name for f in src.glob('*.c') if f.name != 'luac.c']
            subprocess.run(['gcc','-std=gnu17','-O2',*sources,'-o','../lua.exe'],cwd=src,
                           check=True,env={**os.environ,'TEMP':tmp,'TMP':tmp})
        if name == 'rustc':
            shutil.copytree(ROOT/'rust-std/lib',unpacked/folder/'lib',dirs_exist_ok=True)
        (unpacked / folder).rename(dest)
    if name == 'go':
        prepare_go(dest)
    print('Ready', dest, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tools', nargs='+', choices=[*PACKAGES,'science'])
    args = parser.parse_args()
    ROOT.mkdir(exist_ok=True)
    for tool in args.tools:
        fetch(tool)
