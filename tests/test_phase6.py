"""Exercise the Windows listener and check Linux policy without running probes on Windows."""
import errno
import http.client
import json
from pathlib import Path
import runpy
import sys
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

from app import make_server
from engine.memory import classify_memory
from engine.runner import result, run


class Loopback(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        server = make_server(0, Path(folder.name)/'test.db')
        self.assertEqual(server.server_address[0], '127.0.0.1')
        self.port = server.server_port
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

    def request(self, address, hosts, origins=None):
        conn = http.client.HTTPConnection(address, self.port, timeout=8)
        try:
            post = origins is not None
            body = json.dumps(dict(lesson='py-loop', action='notes', value='local')).encode()
            conn.putrequest('POST' if post else 'GET', '/api/action' if post else '/api/health',
                            skip_host=True)
            for host in hosts:
                conn.putheader('Host', host)
            for origin in origins or []:
                conn.putheader('Origin', origin)
            if post:
                conn.putheader('Content-Type', 'application/json')
                conn.putheader('Content-Length', str(len(body)))
            conn.endheaders(body if post else None)
            response = conn.getresponse()
            response.read()
            return response.status
        finally:
            conn.close()

    def test_addresses(self):
        for address in ('localhost', '127.0.0.1'):
            host = f'{address}:{self.port}'
            other = 'localhost' if address=='127.0.0.1' else '127.0.0.1'
            with self.subTest(address=address):
                self.assertEqual(self.request(address, [host]), 200)
                self.assertEqual(self.request(address, [host], ['http://'+host]), 200)
                self.assertEqual(self.request(address, [host], []), 200)
                for origins in ([''], ['null'], ['https://'+host], ['http://other.invalid'],
                                [f'http://{other}:{self.port}'], ['http://'+host, 'http://'+host]):
                    self.assertEqual(self.request(address, [host], origins), 403, origins)

    def test_bad_hosts(self):
        for hosts in ([], ['localhost'], ['127.0.0.1:0'], [f'other.invalid:{self.port}'],
                      [f'localhost:{self.port}', f'127.0.0.1:{self.port}']):
            self.assertEqual(self.request('127.0.0.1', hosts), 403, hosts)
            self.assertEqual(self.request('127.0.0.1', hosts, []), 403, hosts)


class Memory(unittest.TestCase):
    def test_runtime_diagnostics(self):
        for diagnostic in ('Traceback ...\nMemoryError', 'std::bad_alloc',
                           'Exception in thread "main" java.lang.OutOfMemoryError: Java heap space',
                           'FATAL ERROR: Reached heap limit Allocation failed - JavaScript heap out of memory',
                           'memory allocation of 400000000 bytes failed', 'Cannot allocate memory'):
            reply = classify_memory(result('Runtime Error', diagnostic))
            self.assertEqual(reply['status'], 'Runtime Error')
            self.assertTrue(reply['stderr'].startswith('Memory limit'), diagnostic)
            self.assertIn(diagnostic, reply['stderr'])
        reply = classify_memory(result('Runtime Error', 'MemoryError\n'+'界'*35000))
        self.assertLessEqual(len(reply['stderr'].encode()), 65536)

    def test_distinct_outcomes(self):
        for status in ('Compilation Error','Cancelled','OK','Output Limit Exceeded',
                       'Time Limit Exceeded','Sandbox Error'):
            self.assertEqual(classify_memory(result(status,'MemoryError')), result(status,'MemoryError'))
        for code in (-9, -11, 1, 137):
            reply = dict(result('Runtime Error','ValueError: bad input'), exit_code=code)
            self.assertEqual(classify_memory(reply)['stderr'], 'ValueError: bad input')
        for code in (0xc0000017, 0xc000012d):
            reply = dict(result('Runtime Error'), exit_code=code)
            self.assertIn('Memory limit', classify_memory(reply, windows=True)['stderr'])


class Policy(unittest.TestCase):
    def test_seccomp_rules(self):
        # Inspect rule registration on either platform. Never load a real
        # filter, drop capabilities or change resource limits in the test host.
        libc, sec, limits = Mock(), Mock(), Mock()
        libc.prctl.return_value = libc.capset.return_value = 0
        sec.seccomp_rule_add.return_value = sec.seccomp_rule_add_array.return_value = 0
        sec.seccomp_load.return_value = 0
        numbers = {}
        sec.seccomp_syscall_resolve_name.side_effect = lambda name: numbers.setdefault(name.decode(), len(numbers))
        with patch.dict(sys.modules, resource=limits), patch('ctypes.CDLL', side_effect=[libc,sec]):
            worker = runpy.run_path(str(Path(__file__).resolve().parents[1]/'engine/sandbox.py'))
        for threaded in (False, True):
            sec.reset_mock()
            worker['restrict'](False, threaded=threaded)
            denied = {call.args[2] for call in sec.seccomp_rule_add.call_args_list
                      if call.args[1] == 0x50000 | errno.EPERM}
            for name in ('socket','connect','mount','ptrace','fork','vfork','unshare','setns'):
                self.assertIn(numbers[name], denied)
            if not threaded:
                self.assertTrue({numbers['clone'],numbers['clone3']} <= denied)
            else:
                self.assertIn(numbers['clone'], {c.args[2] for c in sec.seccomp_rule_add_array.call_args_list})
            sec.seccomp_load.assert_called_once()


@unittest.skipUnless(sys.platform=='linux', 'Requires the real Linux namespace sandbox')
class LinuxIsolation(unittest.TestCase):
    def test_runtime_denials(self):
        # Invalid arguments for privileged operations avoid changing state.
        source = """
import ctypes, errno, os, socket
lib = ctypes.CDLL(None, use_errno=True)
for name in ('mount', 'ptrace'):
    ctypes.set_errno(0)
    assert getattr(lib, name)(-1 if name=='ptrace' else None, None, None, 0, None)==-1
    assert ctypes.get_errno()==errno.EPERM, name
for operation in (socket.socket, os.fork):
    try:
        operation()
    except OSError as exc:
        assert exc.errno==errno.EPERM
    else:
        raise AssertionError(operation)
for directory in ('/', '/usr', '/dev'):
    try:
        open(os.path.join(directory, 'cq-write-check'), 'x')
    except OSError as exc:
        assert exc.errno in (errno.EROFS, errno.EACCES, errno.EPERM)
    else:
        raise AssertionError(directory)
with open('/work/local', 'w') as target:
    target.write('local')
print('blocked')
"""
        reply = run('python', source)
        self.assertEqual(reply['status'], 'OK', reply)
        self.assertEqual(reply['stdout'].strip(), 'blocked')

    def test_allocation_failure(self):
        reply = run('python', 'bytearray(300 * 1024 * 1024)')
        self.assertEqual(reply['status'], 'Runtime Error', reply)
        self.assertIn('Memory limit', reply['stderr'])
