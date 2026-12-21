"""Launcher and filesystem regressions using only disposable progress."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import Store, make_server
from engine.workshop import validate_files
import windows_start


class LaunchTests(unittest.TestCase):
    def test_paths(self):
        for name in ('NUL .txt', 'COM0.py', 'Lpt1 /x.py', 'a\\b.py', 'aux.txt/b.py'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                validate_files({name: ''})
        validate_files({'dir/main.py': 'print("你好")'})

    def test_concurrent_progress_and_release(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'Café 学习.sqlite3'
            store = Store(path)
            with ThreadPoolExecutor(max_workers=4) as pool:
                list(pool.map(lambda i: store.action('py-hello', 'submit', '错'), range(12)))
            self.assertEqual(Store(path).state()['py-hello']['attempts'], 12)
            path.rename(path.with_suffix('.bak'))

    def test_browser_fallback(self):
        url = 'http://127.0.0.1:8765/'
        with patch.object(sys, 'platform', 'win32'), patch.object(
                os, 'startfile', create=True) as launch, patch.object(
                windows_start.webbrowser, 'open', return_value=False):
            windows_start.open_browser(url)
            launch.assert_called_once_with(url)

    def test_exclusive_port(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'progress.db'
            with make_server(0, path) as first:
                with self.assertRaises(OSError):
                    with make_server(first.server_port, path):
                        self.fail('Duplicate listener')

    @unittest.skipUnless(sys.platform == 'win32', 'Windows batch files')
    def test_batch_launch(self):
        with tempfile.TemporaryDirectory(prefix='CQ test 学 ') as folder:
            root = Path(folder)
            for name in ('engine', 'content', 'static', 'tools'):
                shutil.copytree(ROOT / name, root / name)
            for source in [*ROOT.glob('*.bat'), ROOT / 'app.py', ROOT / 'windows_start.py']:
                shutil.copy2(source, root)

            def batch(command):
                return subprocess.run('cmd.exe /d /c ' + command, cwd=root,
                                      env={**os.environ, 'CQ_WINDOWS_RUNNER':'0'},
                                      stdin=subprocess.DEVNULL, capture_output=True,
                                      encoding='utf-8', errors='replace', timeout=45)

            check = batch('install.bat')
            self.assertEqual(check.returncode, 0, check)
            self.assertIn('SQLite', check.stdout)
            self.assertNotEqual(batch('start.bat 65536').returncode, 0)
            with make_server(0, root / 'other.db') as first:
                busy = batch(f'start.bat {first.server_port} --no-browser')
                self.assertNotEqual(busy.returncode, 0)
                self.assertIn('busy', busy.stdout)
            # Replace only the browser in this copy. Check live HTTP before
            # simulating Ctrl+C so the actual batch process shuts down normally.
            (root / 'webbrowser.py').write_text(
                "import json\n"
                "from urllib.request import build_opener, ProxyHandler\n"
                "class Error(Exception): pass\n"
                "def open(url):\n"
                "    with build_opener(ProxyHandler({})).open(url, timeout=5) as page:\n"
                "        assert b'CodeQuest' in page.read()\n"
                "    with build_opener(ProxyHandler({})).open(url+'api/runtime',timeout=15) as r:\n"
                "        print('Trusted mode', json.load(r)['enabled'])\n"
                "    print('Browser received', url)\n"
                "    raise KeyboardInterrupt\n", encoding='utf-8')
            result = batch(f'call "START CODEQUEST.bat" {first.server_port}')
            self.assertEqual(result.returncode, 0, result)
            self.assertIn(f'Browser received http://127.0.0.1:{first.server_port}/', result.stdout)
            self.assertIn('Trusted mode False', result.stdout)
            trusted = batch('start.bat --trusted')
            self.assertEqual(trusted.returncode, 0, trusted)
            self.assertIn('Trusted mode True', trusted.stdout)
            diagnostic = batch('diagnose-windows.bat')
            self.assertEqual(diagnostic.returncode, 0, diagnostic)
            report = json.loads((root / 'diagnostic-windows.json').read_text(encoding='utf-8'))
            self.assertTrue(report['http']['ok'])
