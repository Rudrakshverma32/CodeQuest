"""Security primitives for CodeQuest Phase 1.

Provides:
- Argon2id password hashing (via argon2-cffi; scrypt fallback only if unavailable).
- User accounts, hashed opaque sessions, CSRF tokens, and RBAC (learner, admin).
- Idempotent per-user SQLite schema migration that preserves existing local data.
- Thread-safe sliding-window rate limiter.
- Environment-driven host/bind/cookie/auth configuration for HTTPS deployments.
"""
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import threading
import time

try:
    from argon2 import PasswordHasher as _Argon2Hasher, Type as _Argon2Type
    from argon2.exceptions import VerifyMismatchError, InvalidHashError, VerificationError
    _HAS_ARGON2 = True
    _ARGON2 = _Argon2Hasher(time_cost=3, memory_cost=65536, parallelism=4, hash_len=32, salt_len=16, type=_Argon2Type.ID)
except ImportError:  # pragma: no cover
    _HAS_ARGON2 = False
    _ARGON2 = None

SESSION_COOKIE = 'cq_session'
SESSION_TTL_SECONDS = 7 * 24 * 3600
USERNAME_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.-]{2,31}$')
VALID_ROLES = ('learner', 'admin')
LOCAL_USER_ID = 1


def has_argon2():
    return _HAS_ARGON2


def hash_password(password):
    if not isinstance(password, str) or len(password) < 8 or len(password) > 256:
        raise ValueError('Password must be 8–256 characters.')
    if _HAS_ARGON2:
        return _ARGON2.hash(password)
    salt = secrets.token_bytes(16)
    derived = hashlib.scrypt(password.encode('utf-8'), salt=salt, n=2**14, r=8, p=1, dklen=32)
    return f'scrypt$16384$8$1${salt.hex()}${derived.hex()}'


def verify_password(stored_hash, password):
    if not stored_hash or stored_hash == '!' or not isinstance(password, str):
        return False
    if stored_hash.startswith('$argon2'):
        if not _HAS_ARGON2:
            return False
        try:
            return _ARGON2.verify(stored_hash, password)
        except (VerifyMismatchError, InvalidHashError, VerificationError):
            return False
    if stored_hash.startswith('scrypt$'):
        try:
            _, n_s, r_s, p_s, salt_hex, digest_hex = stored_hash.split('$', 5)
            actual = hashlib.scrypt(
                password.encode('utf-8'),
                salt=bytes.fromhex(salt_hex),
                n=int(n_s), r=int(r_s), p=int(p_s), dklen=32,
            )
            return hmac.compare_digest(actual.hex(), digest_hex)
        except (ValueError, TypeError):
            return False
    return False


def hash_token(raw_token):
    return hashlib.sha256(raw_token.encode('utf-8')).hexdigest()


def parse_cookies(header_value):
    cookies = {}
    if not header_value:
        return cookies
    for part in header_value.split(';'):
        if '=' not in part:
            continue
        k, v = part.split('=', 1)
        cookies[k.strip()] = v.strip()
    return cookies


def format_session_cookie(raw_token, *, secure=False, max_age=SESSION_TTL_SECONDS):
    attrs = [
        f'{SESSION_COOKIE}={raw_token}',
        'Path=/',
        'HttpOnly',
        'SameSite=Lax',
        f'Max-Age={int(max_age)}',
    ]
    if secure:
        attrs.append('Secure')
    return '; '.join(attrs)


def clear_session_cookie(*, secure=False):
    return format_session_cookie('', secure=secure, max_age=0)


@dataclass(frozen=True)
class HostConfig:
    bind_host: str
    allowed_hosts: tuple
    auth_required: bool
    cookie_secure: bool
    public_mode: bool

    @classmethod
    def from_env(cls):
        bind_host = os.environ.get('CQ_BIND_HOST', '127.0.0.1').strip() or '127.0.0.1'
        raw_hosts = os.environ.get('CQ_ALLOWED_HOSTS', '').strip()
        allowed = tuple(h.strip().lower() for h in raw_hosts.split(',') if h.strip())
        auth_mode = os.environ.get('CQ_AUTH_MODE', 'optional').strip().lower()
        auth_required = auth_mode == 'required'
        cookie_secure = os.environ.get('CQ_COOKIE_SECURE', '0').strip() in ('1', 'true', 'yes')
        public_mode = os.environ.get('CQ_PUBLIC_MODE', '0').strip() in ('1', 'true', 'yes')
        return cls(
            bind_host=bind_host,
            allowed_hosts=allowed,
            auth_required=auth_required,
            cookie_secure=cookie_secure,
            public_mode=public_mode,
        )

    def is_host_allowed(self, host_header, port):
        if not host_header:
            return False
        h = host_header.strip().lower()
        defaults = (f'127.0.0.1:{port}', f'localhost:{port}', f'[::1]:{port}')
        if h in defaults:
            return True
        if h in self.allowed_hosts:
            return True
        if ':' in h and h.rsplit(':', 1)[0] in self.allowed_hosts:
            return True
        return False

    def is_origin_allowed(self, origin, host_header):
        if not origin:
            return True
        o = origin.strip().lower()
        h = host_header.strip().lower()
        if self.cookie_secure:
            return o == f'https://{h}'
        return o in (f'http://{h}', f'https://{h}')


class RateLimiter:
    """Thread-safe sliding-window rate limiter keyed by (bucket, client_key)."""
    def __init__(self, limits=None):
        self.limits = limits or {
            'auth': (10, 60.0),
            'code': (20, 60.0),
            'mentor': (20, 60.0),
        }
        self._hits = {}
        self._lock = threading.Lock()

    def allow(self, bucket, key):
        limit, window = self.limits.get(bucket, (60, 60.0))
        now = time.monotonic()
        cutoff = now - window
        full_key = (bucket, str(key))
        with self._lock:
            dq = self._hits.get(full_key)
            if dq is None:
                dq = deque()
                self._hits[full_key] = dq
            while dq and dq[0] <= cutoff:
                dq.popleft()
            if len(dq) >= limit:
                retry_after = max(1, int(window - (now - dq[0])) + 1)
                return False, retry_after
            dq.append(now)
            # Bounded memory cleanup
            if len(self._hits) > 4096:
                stale = [k for k, v in self._hits.items() if not v or v[-1] <= cutoff]
                for k in stale:
                    del self._hits[k]
            return True, 0


def _table_columns(db, table_name):
    return [r[1] for r in db.execute(f'PRAGMA table_info("{table_name}")')]


def _has_table(db, table_name):
    return db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table_name,)
    ).fetchone() is not None


def migrate_per_user(db):
    """Idempotently add users/sessions tables and user_id scoping without data loss."""
    db.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('learner','admin')) DEFAULT 'learner',
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""")
    db.execute("""CREATE TABLE IF NOT EXISTS sessions (
        token_hash TEXT PRIMARY KEY,
        user_id INTEGER NOT NULL,
        csrf_token TEXT NOT NULL,
        expires_at TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    )""")
    db.execute('CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id)')
    # Local default profile owns pre-migration single-user data; cannot log in via password.
    db.execute(
        "INSERT OR IGNORE INTO users(id, username, password_hash, role) VALUES (?, 'local', '!', 'admin')",
        (LOCAL_USER_ID,),
    )
    # Add isolated per-user progress table keyed by (user_id, lesson) for additional accounts,
    # keeping legacy single-user tables untouched for backward compatibility with local mode.
    db.execute("""CREATE TABLE IF NOT EXISTS user_progress (
        user_id INTEGER NOT NULL,
        lesson TEXT NOT NULL,
        solved INTEGER NOT NULL DEFAULT 0,
        hints INTEGER NOT NULL DEFAULT 0,
        revealed INTEGER NOT NULL DEFAULT 0,
        attempts INTEGER NOT NULL DEFAULT 0,
        draft TEXT NOT NULL DEFAULT '',
        notes TEXT NOT NULL DEFAULT '',
        bookmark INTEGER NOT NULL DEFAULT 0,
        PRIMARY KEY(user_id, lesson),
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    )""")
    db.execute("""CREATE TABLE IF NOT EXISTS user_coding (
        user_id INTEGER NOT NULL,
        lesson TEXT NOT NULL,
        draft TEXT,
        solved INTEGER NOT NULL DEFAULT 0,
        attempts INTEGER NOT NULL DEFAULT 0,
        hints INTEGER NOT NULL DEFAULT 0,
        revealed INTEGER NOT NULL DEFAULT 0,
        PRIMARY KEY(user_id, lesson),
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    )""")
    # One-time idempotent seed of existing local progress rows into user_progress for user_id=1.
    if _has_table(db, 'progress'):
        db.execute("""INSERT OR IGNORE INTO user_progress
            (user_id, lesson, solved, hints, revealed, attempts, draft, notes, bookmark)
            SELECT ?, lesson, solved, hints, revealed, attempts, draft, notes, bookmark
            FROM progress""", (LOCAL_USER_ID,))
    if _has_table(db, 'coding'):
        db.execute("""INSERT OR IGNORE INTO user_coding
            (user_id, lesson, draft, solved, attempts, hints, revealed)
            SELECT ?, lesson, draft, solved, attempts, hints, revealed
            FROM coding""", (LOCAL_USER_ID,))


class AuthStore:
    def __init__(self, store):
        self.store = store
        with store.connect() as db:
            migrate_per_user(db)

    def _now_iso(self, offset_seconds=0):
        return (datetime.now(timezone.utc) + timedelta(seconds=offset_seconds)).strftime('%Y-%m-%d %H:%M:%S')

    def real_admin_exists(self, db):
        row = db.execute(
            "SELECT 1 FROM users WHERE role='admin' AND id != ? LIMIT 1", (LOCAL_USER_ID,)
        ).fetchone()
        return row is not None

    def register(self, username, password, role=None):
        if not isinstance(username, str) or not USERNAME_RE.fullmatch(username.strip()):
            raise ValueError('Username must be 3–32 chars (letters, digits, _, ., -).')
        uname = username.strip().lower()
        if uname == 'local':
            raise ValueError('Username is reserved.')
        pw_hash = hash_password(password)
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            if role is None:
                assigned_role = 'admin' if not self.real_admin_exists(db) else 'learner'
            else:
                if role not in VALID_ROLES:
                    raise ValueError('Invalid role.')
                assigned_role = role
            try:
                cur = db.execute(
                    'INSERT INTO users(username, password_hash, role) VALUES (?, ?, ?)',
                    (uname, pw_hash, assigned_role),
                )
                uid = cur.lastrowid
            except sqlite3.IntegrityError as exc:
                raise ValueError('Username already exists.') from exc
            user = {'id': uid, 'username': uname, 'role': assigned_role}
            token, csrf = self._create_session(db, uid)
        return user, token, csrf

    def login(self, username, password):
        if not isinstance(username, str) or not isinstance(password, str):
            raise ValueError('Invalid credentials.')
        uname = username.strip().lower()
        with self.store.connect() as db:
            row = db.execute(
                'SELECT id, username, password_hash, role FROM users WHERE username=?', (uname,)
            ).fetchone()
            if not row or not verify_password(row['password_hash'], password):
                raise ValueError('Invalid username or password.')
            # Transparently upgrade legacy scrypt hashes to Argon2id when installed
            if _HAS_ARGON2 and not row['password_hash'].startswith('$argon2'):
                db.execute(
                    'UPDATE users SET password_hash=? WHERE id=?',
                    (hash_password(password), row['id']),
                )
            user = {'id': row['id'], 'username': row['username'], 'role': row['role']}
            token, csrf = self._create_session(db, row['id'])
        return user, token, csrf

    def _create_session(self, db, user_id):
        raw_token = secrets.token_urlsafe(32)
        csrf_token = secrets.token_urlsafe(24)
        now_s = self._now_iso()
        exp_s = self._now_iso(SESSION_TTL_SECONDS)
        db.execute('DELETE FROM sessions WHERE expires_at < ?', (now_s,))
        db.execute(
            'INSERT INTO sessions(token_hash, user_id, csrf_token, expires_at) VALUES (?, ?, ?, ?)',
            (hash_token(raw_token), user_id, csrf_token, exp_s),
        )
        return raw_token, csrf_token

    def resolve_session(self, raw_token):
        if not raw_token or len(raw_token) > 256:
            return None
        th = hash_token(raw_token)
        now_s = self._now_iso()
        with self.store.connect() as db:
            row = db.execute("""
                SELECT s.user_id, s.csrf_token, s.expires_at, u.username, u.role
                FROM sessions s
                JOIN users u ON u.id = s.user_id
                WHERE s.token_hash = ? AND s.expires_at >= ?
            """, (th, now_s)).fetchone()
            if not row:
                return None
            return {
                'id': row['user_id'],
                'username': row['username'],
                'role': row['role'],
                'csrf_token': row['csrf_token'],
            }

    def logout(self, raw_token):
        if not raw_token:
            return
        with self.store.connect() as db:
            db.execute('DELETE FROM sessions WHERE token_hash=?', (hash_token(raw_token),))

    def verify_csrf(self, session, provided):
        if not session:
            return True
        if not isinstance(provided, str) or not provided:
            return False
        return hmac.compare_digest(session['csrf_token'], provided)
