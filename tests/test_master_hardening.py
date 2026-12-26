"""Reliability & hardening tests: X-Request-ID, Idempotency-Key, log redaction, CircuitBreaker."""
import json
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import make_server, redact_dict
from engine.mentor import CircuitBreaker


class MasterHardeningTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.server = make_server(0, Path(self.tmp.name) / 'h.db')
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f'http://127.0.0.1:{self.server.server_port}'

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self.tmp.cleanup()

    def test_request_id_echo_and_sanitization(self):
        req = urllib.request.Request(f'{self.base}/api/health', headers={'X-Request-ID': 'trace-abc_123'})
        with urllib.request.urlopen(req, timeout=5) as r:
            self.assertEqual(r.headers.get('X-Request-ID'), 'trace-abc_123')
        bad = urllib.request.Request(f'{self.base}/api/health', headers={'X-Request-ID': 'bad id!!'})
        with urllib.request.urlopen(bad, timeout=5) as r:
            rid = r.headers.get('X-Request-ID', '')
            self.assertTrue(rid and rid != 'bad id' and len(rid) == 16)

    def test_idempotency_key_deduplicates_mutation(self):
        body = json.dumps({'lesson': 'py-vars', 'action': 'submit', 'value': '30'}).encode('utf-8')
        headers = {'Content-Type': 'application/json', 'Idempotency-Key': 'idem-key-0001'}
        req1 = urllib.request.Request(f'{self.base}/api/action', data=body, headers=headers, method='POST')
        with urllib.request.urlopen(req1, timeout=5) as r1:
            d1 = json.load(r1)
            self.assertEqual(d1['progress']['attempts'], 1)
            self.assertIsNone(r1.headers.get('X-Idempotency-Replayed'))
        req2 = urllib.request.Request(f'{self.base}/api/action', data=body, headers=headers, method='POST')
        with urllib.request.urlopen(req2, timeout=5) as r2:
            d2 = json.load(r2)
            self.assertEqual(r2.headers.get('X-Idempotency-Replayed'), '1')
            self.assertEqual(d2['progress']['attempts'], 1)

    def test_log_redaction(self):
        cleaned = redact_dict({'path': '/api/auth/login', 'password': 'secret', 'nested': {'csrf_token': 'xyz', 'ok': True}})
        self.assertEqual(cleaned['password'], '[REDACTED]')
        self.assertEqual(cleaned['nested']['csrf_token'], '[REDACTED]')
        self.assertEqual(cleaned['nested']['ok'], True)

    def test_circuit_breaker_trips_and_recovers(self):
        cb = CircuitBreaker(threshold=2, cooldown=0.05)
        self.assertTrue(cb.allow())
        cb.record_failure()
        self.assertTrue(cb.allow())
        cb.record_failure()
        self.assertFalse(cb.allow())
        time.sleep(0.08)
        self.assertTrue(cb.allow())
        cb.record_success()
        self.assertEqual(cb.failures, 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
