"""Phase 2 tests: split small endpoints, pagination, search, gzip cache, ETag/304, hot-read cache."""
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import make_server


class Phase2Performance(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.server = make_server(0, Path(self.tmp.name) / 'p2.db')
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f'http://127.0.0.1:{self.server.server_port}'

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self.tmp.cleanup()

    def test_courses_pagination_and_search(self):
        with urllib.request.urlopen(f'{self.base}/api/courses?page=1&limit=5') as r:
            d = json.load(r)
            self.assertEqual(r.status, 200)
            self.assertEqual(len(d['courses']), 5)
            self.assertEqual(d['total'], 28)
            self.assertEqual(d['total_pages'], 6)
            self.assertIn('lesson_count', d['courses'][0])
            self.assertNotIn('lessons', d['courses'][0])
        with urllib.request.urlopen(f'{self.base}/api/courses?q=python') as r:
            d = json.load(r)
            self.assertTrue(any(c['id'] == 'python' for c in d['courses']))
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(f'{self.base}/api/courses?page=abc')
        self.assertEqual(ctx.exception.code, 400)

    def test_on_demand_course_lesson_and_state(self):
        with urllib.request.urlopen(f'{self.base}/api/courses/python') as r:
            c = json.load(r)
            self.assertEqual(c['id'], 'python')
            self.assertGreater(len(c['lessons']), 0)
            self.assertNotIn('answer', c['lessons'][0])
        with urllib.request.urlopen(f'{self.base}/api/lessons/py-hello') as r:
            l = json.load(r)
            self.assertEqual(l['id'], 'py-hello')
            self.assertNotIn('answer', l)
        with urllib.request.urlopen(f'{self.base}/api/state') as r:
            st = json.load(r)
            self.assertIn('progress', st)
            self.assertNotIn('courses', st)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(f'{self.base}/api/courses/does-not-exist')
        self.assertEqual(ctx.exception.code, 404)

    def test_gzip_cache_and_etag_304(self):
        req1 = urllib.request.Request(f'{self.base}/api/courses/python', headers={'Accept-Encoding': 'gzip'})
        with urllib.request.urlopen(req1) as r1:
            self.assertEqual(r1.status, 200)
            self.assertEqual(r1.headers.get('Content-Encoding'), 'gzip')
            etag = r1.headers.get('ETag')
            self.assertTrue(etag)
            self.assertIn('max-age=300', r1.headers.get('Cache-Control', ''))
        req2 = urllib.request.Request(f'{self.base}/api/courses/python', headers={'Accept-Encoding': 'gzip', 'If-None-Match': etag})
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req2)
        self.assertEqual(ctx.exception.code, 304)

    def test_static_gzip_cache_served(self):
        req = urllib.request.Request(f'{self.base}/styles.css', headers={'Accept-Encoding': 'gzip'})
        with urllib.request.urlopen(req) as r:
            self.assertEqual(r.status, 200)
            self.assertEqual(r.headers.get('Content-Encoding'), 'gzip')
            self.assertTrue(r.headers.get('ETag'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
