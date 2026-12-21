"""Windows-only process tests use fixed programs, never user-supplied sources."""
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine import runner, runner_windows
from engine.jobs import Coding, EXERCISES, normalize
from app import Store


class Selection(unittest.TestCase):
    def test_disabled(self):
        with patch.object(sys, 'platform', 'win32'), patch.dict(os.environ, CQ_WINDOWS_RUNNER='0'):
            self.assertFalse(runner.readiness()['ready'])
            for lang in ('python','html','sql'):
                response = runner.run(lang, '')
                self.assertEqual(response['status'], 'Unavailable')
                self.assertIn('CQ_WINDOWS_RUNNER=1', response['stderr'])

    def test_missing_tools(self):
        with patch.object(sys, 'platform', 'win32'), patch.dict(os.environ, CQ_WINDOWS_RUNNER='1'), \
                patch.object(runner_windows, 'binary', return_value=None), \
                patch.object(runner_windows.importlib.util, 'find_spec', return_value=True):
            self.assertFalse(runner.readiness()['languages']['java'])
            self.assertIn('javac', runner.run('java', '')['stderr'])
            self.assertEqual(runner.run('python', 'X'*24001)['status'], 'Invalid Request')
            self.assertEqual(runner.run('python','','x'*8001)['status'], 'Invalid Request')
            self.assertEqual(runner.run('python','',files={'../x.py':''},entry='../x.py')['status'], 'Invalid Request')

    def test_wsl_uses_linux(self):
        with patch.object(sys, 'platform', 'linux'), patch.dict(os.environ, CQ_WINDOWS_RUNNER='1'), \
                patch.object(runner.shutil, 'which', return_value=None), \
                patch.object(runner_windows,'run') as windows:
            self.assertEqual(runner.run('python','')['status'], 'Unavailable')
            windows.assert_not_called()


@unittest.skipUnless(sys.platform == 'win32', 'Requires Windows Job Objects')
class WindowsExecution(unittest.TestCase):
    def setUp(self):
        for replacement in (patch.dict(os.environ, CQ_WINDOWS_RUNNER='1'),
                            patch.object(runner_windows, 'approve', return_value=None)):
            replacement.start()
            self.addCleanup(replacement.stop)

    def test_hello_and_stdin(self):
        r = runner.run('python','print("Hello",input())','世界\n')
        self.assertEqual((r['status'],r['stdout']),('OK','Hello 世界\n'),r)

    def test_desktop_denied(self):
        with patch.object(runner_windows,'approve',return_value=runner.result('Cancelled')):
            self.assertEqual(runner.run('python','print(1)')['status'],'Cancelled')

    def test_limits(self):
        for source, expected in [
            ('while True: pass','Time Limit Exceeded'),
            ('import time; time.sleep(90)','Time Limit Exceeded'),
            ('x=bytearray(900*1024*1024)','Runtime Error'),
            ('print("a"*1000000)','Output Limit Exceeded'),
            ('import sys;sys.stderr.write("x"*65536)','Output Limit Exceeded'),
            ('1/0','Runtime Error')]:
            with self.subTest(source=source):
                r = runner.run('python',source)
                self.assertEqual(r['status'],expected,r['stderr'][:120])
                if 'bytearray' in source:
                    self.assertIn('Memory limit',r['stderr'])
                for stream in ('stdout','stderr'):
                    self.assertLessEqual(len(r[stream].encode()),65536)

    def test_cancel(self):
        cancel = threading.Event()
        timer = threading.Timer(.5,cancel.set)
        timer.start()
        self.addCleanup(timer.cancel)
        r = runner.run('python','import time;time.sleep(60)',cancel=cancel)
        self.assertEqual(r['status'],'Cancelled',r)
        self.assertLess(r['ms'],5000)

    def test_no_unlimited_fallback(self):
        with patch('engine.windows_job.attach',side_effect=OSError('job unavailable')):
            r = runner.run('python','print("should not run")')
            self.assertEqual(r['status'],'Sandbox Error')
            self.assertEqual(r['stdout'],'')

    def test_cancel_compiler_tree(self):
        from engine.windows_job import invoke
        stop = threading.Event()
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            # A child inheriting stdout would keep the reader blocked after
            # cancellation if only the compiler process were terminated.
            child = "from pathlib import Path;import time;Path('started').touch();time.sleep(25)"
            source = ("import subprocess,sys,time;subprocess.Popen([sys.executable,'-c',"
                      + repr(child) + "]);time.sleep(25)")
            def cancel_when_ready():
                for _ in range(200):
                    if (work/'started').exists():
                        break
                    time.sleep(.05)
                stop.set()
            waiter = threading.Thread(target=cancel_when_ready)
            waiter.start()
            response = invoke([sys.executable,'-c',source],work,'',stop,building=True)
            waiter.join()
            self.assertTrue((work/'started').exists())
            self.assertEqual(response['status'],'Cancelled')
            self.assertLess(response['ms'],15000)

    def test_windows_tempfile(self):
        if not runner_windows.binary('gcc'):
            self.skipTest('MinGW GCC missing')
        source = '#include <stdio.h>\nint main(void){FILE *f=tmpfile();if(!f)return 1;fclose(f);}'
        response = runner.run('c',source)
        self.assertEqual(response['status'],'OK',response)

    def test_csharp_utf8(self):
        if not runner_windows.binary('csc'):
            self.skipTest('C# compiler missing')
        r = runner.run('csharp', EXERCISES['csharp-units']['solution'], '🚀\n')
        self.assertEqual(normalize(r['stdout']),'2 4',r)

    def test_clean_environment_and_process_limit(self):
        with patch.dict(os.environ, CQ_TEST_SECRET='not inherited'):
            r = runner.run('python',"""import os,subprocess,sys
assert 'CQ_TEST_SECRET' not in os.environ
assert os.getcwd()==os.environ['TEMP']
try: subprocess.run([sys.executable,'-V'])
except OSError: print('blocked')
""")
            self.assertEqual(normalize(r['stdout']),'blocked',r)

    def test_compile_error(self):
        if not runner_windows.binary('gcc'):
            self.skipTest('MinGW GCC missing')
        r = runner.run('c','int main( {')
        self.assertEqual(r['status'],'Compilation Error',r)
        self.assertTrue(r['stderr'])

    def test_grading_and_progress(self):
        with tempfile.TemporaryDirectory() as tmp:
            jobs = Coding(Store(Path(tmp)/'progress.db'))
            ident = 'py-vars'
            job = jobs.start(ident,'submit',EXERCISES[ident]['solution'])['job']
            deadline = time.monotonic()+30
            while time.monotonic()<deadline:
                reply = jobs.poll(job)
                if reply['done']:
                    self.assertEqual(reply['result']['status'],'Accepted',reply)
                    self.assertEqual(jobs.state()[ident]['solved'],1)
                    runner_windows.approve.assert_called_once()
                    return
                time.sleep(.05)
            self.fail('grading timed out')
