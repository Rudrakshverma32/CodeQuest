"""Phase 1 tests: Argon2id accounts, cookies/CSRF, per-user progress, RBAC, rate limits, env hosts, backups."""
import json
import os
import sqlite3
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import Store, make_server
from engine.runner import run as run_code
from engine.security import hash_password, verify_password, has_argon2
from tools.backup import snapshot, verify as verify_backup, restore as restore_backup, list_backups


def _json_req(url, method='GET', body=None, headers=None):
    hdrs = dict(headers or {})
    data = None
    if body is not None:
        data = json.dumps(body).encode('utf-8')
        hdrs.setdefault('Content-Type', 'application/json')
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    with urllib.request.urlopen(req, timeout=8) as r:
        return r.status, dict(r.headers), json.load(r)


class Phase1SecurityAndBackups(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / 'p1.db'

    def tearDown(self):
        self.tmp.cleanup()

    def test_argon2id_hashing(self):
        self.assertTrue(has_argon2(), 'argon2-cffi should be installed for Argon2id')
        h = hash_password('StrongPass!123')
        self.assertTrue(h.startswith('$argon2id$'))
        self.assertTrue(verify_password(h, 'StrongPass!123'))
        self.assertFalse(verify_password(h, 'WrongPass!123'))
        with self.assertRaises(ValueError):
            hash_password('short')

    def test_migration_preserves_existing_data(self):
        # Create a legacy pre-Phase-1 DB with solved row
        con = sqlite3.connect(self.db)
        con.execute('CREATE TABLE progress (lesson TEXT PRIMARY KEY, solved INTEGER NOT NULL DEFAULT 0, hints INTEGER NOT NULL DEFAULT 0, revealed INTEGER NOT NULL DEFAULT 0, attempts INTEGER NOT NULL DEFAULT 0, draft TEXT NOT NULL DEFAULT "", notes TEXT NOT NULL DEFAULT "", bookmark INTEGER NOT NULL DEFAULT 0)')
        con.execute("INSERT INTO progress(lesson, solved, attempts, draft) VALUES ('py-hello', 1, 2, 'ok')")
        con.commit()
        con.close()

        s = make_server(0, self.db)
        try:
            st = Store(self.db)
            self.assertEqual(st.state(1)['py-hello']['solved'], 1)
            con = sqlite3.connect(self.db)
            row = con.execute("SELECT solved, draft FROM user_progress WHERE user_id=1 AND lesson='py-hello'").fetchone()
            con.close()
            self.assertEqual(row, (1, 'ok'))
        finally:
            s.server_close()

    def test_auth_csrf_rbac_and_per_user_isolation(self):
        env = {'CQ_AUTH_MODE': 'required', 'CQ_COOKIE_SECURE': '1', 'CQ_ALLOWED_HOSTS': 'codequest.example.com'}
        with patch.dict(os.environ, env):
            srv = make_server(0, self.db)
            t = threading.Thread(target=srv.serve_forever, daemon=True)
            t.start()
            base = f'http://127.0.0.1:{srv.server_port}'
            try:
                # Env-configured HTTPS domain host accepted
                st, _, data = _json_req(f'{base}/api/health', headers={'Host': 'codequest.example.com'})
                self.assertEqual((st, data['status']), (200, 'ok'))
                # Unauthenticated API rejected when CQ_AUTH_MODE=required
                with self.assertRaises(urllib.error.HTTPError) as ctx:
                    _json_req(f'{base}/api/bootstrap')
                self.assertEqual(ctx.exception.code, 401)

                # First user becomes admin; cookie has HttpOnly, Secure, SameSite=Lax
                st, hdrs, adm = _json_req(f'{base}/api/auth/register', 'POST', {'username': 'alice_admin', 'password': 'AdminPassword!9'})
                self.assertEqual(st, 201)
                self.assertEqual(adm['user']['role'], 'admin')
                set_cookie = hdrs.get('Set-Cookie', '')
                self.assertIn('HttpOnly', set_cookie)
                self.assertIn('SameSite=Lax', set_cookie)
                self.assertIn('Secure', set_cookie)
                adm_cookie = set_cookie.split(';', 1)[0]
                adm_csrf = adm['csrf_token']

                # Second user becomes learner
                st, hdrs, lrn = _json_req(f'{base}/api/auth/register', 'POST', {'username': 'bob_learner', 'password': 'LearnerPassword!9'})
                self.assertEqual(st, 201)
                self.assertEqual(lrn['user']['role'], 'learner')
                lrn_cookie = hdrs.get('Set-Cookie', '').split(';', 1)[0]
                lrn_csrf = lrn['csrf_token']

                # Missing CSRF rejected on state-changing POST
                with self.assertRaises(urllib.error.HTTPError) as ctx:
                    _json_req(f'{base}/api/action', 'POST', {'lesson': 'py-vars', 'action': 'submit', 'value': '30'}, headers={'Cookie': adm_cookie})
                self.assertEqual(ctx.exception.code, 403)

                # Admin solves py-vars; learner MUST remain unsolved
                _, _, r1 = _json_req(f'{base}/api/action', 'POST', {'lesson': 'py-vars', 'action': 'submit', 'value': '30'}, headers={'Cookie': adm_cookie, 'X-CSRF-Token': adm_csrf})
                self.assertTrue(r1['correct'])
                _, _, adm_boot = _json_req(f'{base}/api/bootstrap', headers={'Cookie': adm_cookie})
                _, _, lrn_boot = _json_req(f'{base}/api/bootstrap', headers={'Cookie': lrn_cookie})
                self.assertEqual(adm_boot['progress']['py-vars']['solved'], 1)
                self.assertNotIn('py-vars', lrn_boot['progress'])

                # RBAC: learner blocked from /api/profile and /api/profile/reset
                with self.assertRaises(urllib.error.HTTPError) as ctx:
                    _json_req(f'{base}/api/profile', headers={'Cookie': lrn_cookie})
                self.assertEqual(ctx.exception.code, 403)
                with self.assertRaises(urllib.error.HTTPError) as ctx:
                    _json_req(f'{base}/api/profile/reset', 'POST', {'confirm': 'RESET'}, headers={'Cookie': lrn_cookie, 'X-CSRF-Token': lrn_csrf})
                self.assertEqual(ctx.exception.code, 403)

                # Admin can export and reset
                st, _, exp = _json_req(f'{base}/api/profile', headers={'Cookie': adm_cookie})
                self.assertEqual((st, exp['format']), (200, 'codequest-1'))
                st, _, rst = _json_req(f'{base}/api/profile/reset', 'POST', {'confirm': 'RESET'}, headers={'Cookie': adm_cookie, 'X-CSRF-Token': adm_csrf})
                self.assertTrue(rst['reset'])

                # Rate limiting triggers 429 on repeated login attempts
                got_429 = False
                for _ in range(14):
                    try:
                        _json_req(f'{base}/api/auth/login', 'POST', {'username': 'bob_learner', 'password': 'wrongpassword'})
                    except urllib.error.HTTPError as e:
                        if e.code == 429:
                            self.assertIn('Retry-After', e.headers)
                            got_429 = True
                            break
                self.assertTrue(got_429, 'Expected HTTP 429 from auth rate limiter')
            finally:
                srv.shutdown()
                srv.server_close()
                t.join(timeout=3)

    def test_public_mode_blocks_direct_windows_exec(self):
        if sys.platform != 'win32':
            self.skipTest('Windows-only direct runner gate')
        with patch.dict(os.environ, {'CQ_PUBLIC_MODE': '1', 'CQ_WINDOWS_RUNNER': '1', 'CQ_WINDOWS_NO_PROMPT': '1'}):
            res = run_code('python', 'print(1)')
            self.assertEqual(res['status'], 'Unavailable')
            self.assertIn('public mode', res['stderr'].lower())

    def test_backup_snapshot_verify_and_restore(self):
        st = Store(self.db)
        st.action('py-hello', 'notes', 'before-backup')
        snap = snapshot(self.db, keep=3)
        self.assertTrue(verify_backup(snap)['ok'])
        self.assertGreaterEqual(len(list_backups(self.db)), 1)

        # Mutate live DB, then restore from snapshot and confirm rollback
        st.action('py-hello', 'notes', 'corrupted-edit')
        self.assertEqual(Store(self.db).state()['py-hello']['notes'], 'corrupted-edit')
        res = restore_backup(snap, self.db, confirm=True)
        self.assertTrue(res['ok'])
        self.assertEqual(Store(self.db).state()['py-hello']['notes'], 'before-backup')


if __name__ == '__main__':
    unittest.main(verbosity=2)
