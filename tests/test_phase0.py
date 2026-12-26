"""Phase 0 tests: IPv4/IPv6 loopback binding, Host/Origin allowlist, SW versioning, retry UI."""
import json
import socket
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import make_server


class Phase0Reliability(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.server = make_server(0, Path(self.tmp.name) / 'p0.db')
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.port = self.server.server_port
        self.v4 = f'http://127.0.0.1:{self.port}'

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self.tmp.cleanup()

    def test_ipv4_and_localhost_host_headers(self):
        for host in (f'127.0.0.1:{self.port}', f'localhost:{self.port}', f'LOCALHOST:{self.port}'):
            req = urllib.request.Request(f'{self.v4}/api/health', headers={'Host': host})
            with urllib.request.urlopen(req, timeout=5) as r:
                data = json.load(r)
                self.assertEqual(r.status, 200)
                self.assertEqual(data['status'], 'ok')
                self.assertIn('p95_ms', data)

    def test_ipv6_loopback_when_available(self):
        if not socket.has_ipv6 or getattr(self.server, '_v6_server', None) is None:
            self.skipTest('IPv6 loopback listener unavailable on this host')
        v6 = f'http://[::1]:{self.port}'
        with urllib.request.urlopen(f'{v6}/api/health', timeout=5) as r:
            self.assertEqual(r.status, 200)
            self.assertEqual(json.load(r)['status'], 'ok')

    def test_invalid_host_and_origin_blocked(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(urllib.request.Request(f'{self.v4}/api/health', headers={'Host': 'evil.test'}))
        self.assertEqual(ctx.exception.code, 403)
        req = urllib.request.Request(
            f'{self.v4}/api/action',
            data=b'{}',
            headers={'Content-Type': 'application/json', 'Origin': 'http://evil.test'},
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req)
        self.assertEqual(ctx.exception.code, 403)

    def test_service_worker_versioned_and_skips_api(self):
        with urllib.request.urlopen(f'{self.v4}/sw.js', timeout=5) as r:
            body = r.read().decode('utf-8')
            self.assertEqual(r.status, 200)
            self.assertEqual(r.headers.get('Cache-Control'), 'no-store')
            self.assertIn("cq-static-v", body)
            self.assertNotIn("cq-static-v1", body)
            self.assertIn("startsWith('/api/')", body)
            self.assertIn("no-store", body)

    def test_bootstrap_retry_ui_present(self):
        with urllib.request.urlopen(f'{self.v4}/app.js', timeout=5) as r:
            body = r.read().decode('utf-8')
            self.assertIn('btn-retry-load', body)
            self.assertIn('AbortController', body)
            self.assertIn('bootApp', body)


if __name__ == '__main__':
    unittest.main(verbosity=2)
