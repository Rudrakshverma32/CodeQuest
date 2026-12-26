"""CodeQuest local server. Standard-library server with opt-in isolated coding engine."""
import argparse, gzip, hashlib, json, logging, os, re, socket, sqlite3, sys, threading, time, uuid, webbrowser
from collections import deque
from datetime import datetime, timezone
try:
    import brotli as _brotli
except ImportError:
    _brotli = None
from contextlib import contextmanager
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

from engine.transfer import Transfer, backup
from engine.version import VERSION
from engine.jobs import Coding, EXERCISES, public_exercises
from engine.workshop import Workshop
from engine.mentor import Mentor
from engine import revision
from engine.adventure import Adventure, initialize, record_completion
from engine.security import (
    AuthStore, HostConfig, LOCAL_USER_ID, RateLimiter, migrate_per_user,
    SESSION_COOKIE, clear_session_cookie, format_session_cookie, parse_cookies,
)
from tools.backup import BackupScheduler

ROOT = Path(__file__).resolve().parent
COURSES = json.loads((ROOT/'content/courses.json').read_text(encoding='utf-8'))
REVISION = json.loads((ROOT/'content/revision.json').read_text(encoding='utf-8'))
LESSONS = {l['id']:l for c in COURSES for l in c['lessons']}

def normalize(s):
    return '\n'.join(line.rstrip() for line in s.replace('\r\n','\n').strip().split('\n'))

class Store:
    def __init__(self, path):
        self.path = path
        with self.connect() as db:
            db.execute('CREATE TABLE IF NOT EXISTS progress (lesson TEXT PRIMARY KEY, solved INTEGER NOT NULL DEFAULT 0, hints INTEGER NOT NULL DEFAULT 0, revealed INTEGER NOT NULL DEFAULT 0, attempts INTEGER NOT NULL DEFAULT 0, draft TEXT NOT NULL DEFAULT "", notes TEXT NOT NULL DEFAULT "", bookmark INTEGER NOT NULL DEFAULT 0)')
            initialize(db)
            revision.initialize(db)
            migrate_per_user(db)
    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()
    def state(self, user_id=LOCAL_USER_ID):
        with self.connect() as db:
            if user_id == LOCAL_USER_ID:
                return {r['lesson']: dict(r) for r in db.execute('SELECT * FROM progress') if r['lesson'] in LESSONS}
            rows = db.execute(
                'SELECT lesson, solved, hints, revealed, attempts, draft, notes, bookmark FROM user_progress WHERE user_id=?',
                (user_id,),
            )
            return {r['lesson']: dict(r) for r in rows if r['lesson'] in LESSONS}
    def action(self, ident, action, value=None, user_id=LOCAL_USER_ID):
        if ident not in LESSONS: raise ValueError('Unknown lesson')
        lesson=LESSONS[ident]
        with self.connect() as db:
            if user_id == LOCAL_USER_ID:
                db.execute('INSERT OR IGNORE INTO progress(lesson) VALUES (?)',(ident,))
                if action=='hint':
                    db.execute('UPDATE progress SET hints=MIN(hints+1,?) WHERE lesson=?',(len(lesson['hints']),ident))
                elif action=='solution':
                    db.execute('UPDATE progress SET revealed=1 WHERE lesson=?',(ident,))
                elif action=='submit':
                    if not isinstance(value,str) or len(value)>8000: raise ValueError('Invalid answer')
                    correct=normalize(value)==normalize(lesson['answer'])
                    if correct and db.execute('UPDATE progress SET solved=1 WHERE lesson=? AND solved=0',(ident,)).rowcount:
                        record_completion(db,'theory',ident)
                    db.execute('UPDATE progress SET attempts=attempts+1, draft=? WHERE lesson=?',(value,ident))
                elif action=='draft':
                    if not isinstance(value,str) or len(value)>8000: raise ValueError('Invalid text')
                    db.execute('UPDATE progress SET draft=? WHERE lesson=?',(value,ident))
                elif action=='notes':
                    if not isinstance(value,str) or len(value)>8000: raise ValueError('Invalid text')
                    db.execute('UPDATE progress SET notes=? WHERE lesson=?',(value,ident))
                elif action=='bookmark':
                    db.execute('UPDATE progress SET bookmark=1-bookmark WHERE lesson=?',(ident,))
                else: raise ValueError('Unknown action')
                row=dict(db.execute('SELECT * FROM progress WHERE lesson=?',(ident,)).fetchone())
                # Keep user_progress mirror in sync for user_id=1
                db.execute("""INSERT INTO user_progress(user_id,lesson,solved,hints,revealed,attempts,draft,notes,bookmark)
                    VALUES(?,?,?,?,?,?,?,?,?)
                    ON CONFLICT(user_id,lesson) DO UPDATE SET solved=excluded.solved,hints=excluded.hints,
                    revealed=excluded.revealed,attempts=excluded.attempts,draft=excluded.draft,
                    notes=excluded.notes,bookmark=excluded.bookmark""",
                    (LOCAL_USER_ID,ident,row['solved'],row['hints'],row['revealed'],row['attempts'],row['draft'],row['notes'],row['bookmark']))
            else:
                db.execute('INSERT OR IGNORE INTO user_progress(user_id,lesson) VALUES (?,?)',(user_id,ident))
                if action=='hint':
                    db.execute('UPDATE user_progress SET hints=MIN(hints+1,?) WHERE user_id=? AND lesson=?',(len(lesson['hints']),user_id,ident))
                elif action=='solution':
                    db.execute('UPDATE user_progress SET revealed=1 WHERE user_id=? AND lesson=?',(user_id,ident))
                elif action=='submit':
                    if not isinstance(value,str) or len(value)>8000: raise ValueError('Invalid answer')
                    correct=normalize(value)==normalize(lesson['answer'])
                    if correct:
                        db.execute('UPDATE user_progress SET solved=1 WHERE user_id=? AND lesson=? AND solved=0',(user_id,ident))
                    db.execute('UPDATE user_progress SET attempts=attempts+1, draft=? WHERE user_id=? AND lesson=?',(value,user_id,ident))
                elif action=='draft':
                    if not isinstance(value,str) or len(value)>8000: raise ValueError('Invalid text')
                    db.execute('UPDATE user_progress SET draft=? WHERE user_id=? AND lesson=?',(value,user_id,ident))
                elif action=='notes':
                    if not isinstance(value,str) or len(value)>8000: raise ValueError('Invalid text')
                    db.execute('UPDATE user_progress SET notes=? WHERE user_id=? AND lesson=?',(value,user_id,ident))
                elif action=='bookmark':
                    db.execute('UPDATE user_progress SET bookmark=1-bookmark WHERE user_id=? AND lesson=?',(user_id,ident))
                else: raise ValueError('Unknown action')
                row=dict(db.execute('SELECT lesson,solved,hints,revealed,attempts,draft,notes,bookmark FROM user_progress WHERE user_id=? AND lesson=?',(user_id,ident)).fetchone())
        result={'progress':row}
        if action=='submit': result['correct']=correct
        if row['revealed']: result['solution']={'answer':lesson['answer'],'explanation':lesson['solution']}
        return result

def public_courses():
    return [{**c,'lessons':[{k:v for k,v in l.items() if k not in ('answer','solution')} for l in c['lessons']]} for c in COURSES]

# Precomputed in-memory hot-read caches (eliminates re-filtering 1,674 lessons per request)
_PUBLIC_COURSES = public_courses()
_PUBLIC_COURSES_BY_ID = {c['id']: c for c in _PUBLIC_COURSES}
_PUBLIC_LESSONS_BY_ID = {l['id']: {**l, 'course_id': c['id'], 'course_title': c['title']} for c in _PUBLIC_COURSES for l in c['lessons']}
_COURSE_CATALOG = [
    {
        'id': c['id'],
        'title': c['title'],
        'icon': c['icon'],
        'color': c['color'],
        'description': c['description'],
        'curriculum_status': c.get('curriculum_status'),
        'curriculum_scope': c.get('curriculum_scope'),
        'mastery_guide': c.get('mastery_guide'),
        'lesson_count': len(c['lessons']),
    }
    for c in _PUBLIC_COURSES
]
_PUBLIC_EXERCISES = public_exercises()


class GzipCache:
    """Thread-safe bounded cache storing pre-compressed gzip/brotli bytes and ETags."""
    def __init__(self, maxlen=64):
        self._store = {}
        self._lock = threading.Lock()
        self._maxlen = maxlen

    def get_or_build(self, key, raw_bytes):
        etag = 'W/"' + hashlib.sha1(raw_bytes).hexdigest()[:16] + '"'
        with self._lock:
            hit = self._store.get(key)
            if hit and hit[0] == etag:
                return hit  # (etag, raw_bytes, gz_bytes, br_bytes)
        gz_bytes = gzip.compress(raw_bytes, compresslevel=5) if len(raw_bytes) > 1024 else None
        br_bytes = _brotli.compress(raw_bytes, quality=4) if (_brotli and len(raw_bytes) > 1024) else None
        entry = (etag, raw_bytes, gz_bytes, br_bytes)
        with self._lock:
            if len(self._store) >= self._maxlen:
                self._store.pop(next(iter(self._store)), None)
            self._store[key] = entry
        return entry


class IdempotencyCache:
    """Bounded TTL cache preventing duplicate state mutations on retried POST requests."""
    def __init__(self, ttl=120.0, maxlen=1024):
        self._ttl = ttl
        self._maxlen = maxlen
        self._items = {}
        self._lock = threading.Lock()

    def get(self, key):
        now = time.monotonic()
        with self._lock:
            item = self._items.get(key)
            if not item:
                return None
            exp, result = item
            if exp < now:
                del self._items[key]
                return None
            return result

    def set(self, key, result):
        now = time.monotonic()
        with self._lock:
            if len(self._items) >= self._maxlen:
                expired = [k for k, (exp, _) in self._items.items() if exp < now]
                for k in expired:
                    del self._items[k]
                if len(self._items) >= self._maxlen:
                    self._items.pop(next(iter(self._items)), None)
            self._items[key] = (now + self._ttl, result)


_REDACT_KEYS = frozenset({'password', 'password_hash', 'cookie', 'set-cookie', 'authorization', 'csrf_token', 'x-csrf-token', 'token', 'secret'})
_REQ_ID_RE = re.compile(r'^[A-Za-z0-9_-]{4,64}$')


def redact_dict(data):
    if not isinstance(data, dict):
        return data
    return {k: ('[REDACTED]' if str(k).lower() in _REDACT_KEYS else redact_dict(v)) for k, v in data.items()}

class LocalServer(ThreadingHTTPServer):
    request_queue_size = 32
    daemon_threads = True
    # On Windows SO_REUSEADDR can let two servers listen on the same port.
    if hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
        allow_reuse_address = False

        def server_bind(self):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            super().server_bind()

    def serve_forever(self, poll_interval=0.5):
        v6 = getattr(self, '_v6_server', None)
        if v6 is not None and not getattr(self, '_v6_thread', None):
            t = threading.Thread(target=v6.serve_forever, kwargs={'poll_interval': poll_interval}, daemon=True)
            t.start()
            self._v6_thread = t
        try:
            super().serve_forever(poll_interval=poll_interval)
        finally:
            self._stop_v6()

    def _stop_v6(self):
        v6 = getattr(self, '_v6_server', None)
        t = getattr(self, '_v6_thread', None)
        if v6 is not None and t is not None and t.is_alive():
            try:
                v6.shutdown()
            except Exception:
                pass
            t.join(timeout=2)
            self._v6_thread = None

    def shutdown(self):
        self._stop_v6()
        super().shutdown()

    def server_close(self):
        self._stop_v6()
        sched = getattr(self, '_backup_scheduler', None)
        if sched is not None:
            sched.stop()
            self._backup_scheduler = None
        v6 = getattr(self, '_v6_server', None)
        if v6 is not None:
            try:
                v6.server_close()
            except Exception:
                pass
            self._v6_server = None
        super().server_close()


class LocalServerV6(ThreadingHTTPServer):
    address_family = socket.AF_INET6
    request_queue_size = 32
    daemon_threads = True
    if hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
        allow_reuse_address = False

        def server_bind(self):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
            super().server_bind()


class LatencyTracker:
    """Bounded rolling window for lightweight structured request telemetry."""
    def __init__(self, maxlen=500):
        self._samples = deque(maxlen=maxlen)
        self._lock = threading.Lock()

    def record(self, ms):
        with self._lock:
            self._samples.append(ms)

    def p95(self):
        with self._lock:
            if not self._samples:
                return 0.0
            vals = sorted(self._samples)
        idx = min(len(vals) - 1, max(0, int(round(0.95 * (len(vals) - 1)))))
        return round(vals[idx], 2)


_http_log = logging.getLogger('codequest.http')


def make_server(port=8765, db_path=None):
    db_path=Path(db_path or ROOT/'data/progress.sqlite3'); db_path.parent.mkdir(parents=True,exist_ok=True)
    backup(db_path)
    cfg=HostConfig.from_env()
    store=Store(db_path); auth=AuthStore(store); coding=Coding(store); workshop=Workshop(store); mentor=Mentor(store,LESSONS,EXERCISES); adventure=Adventure(store,COURSES)
    reviews=revision.Revision(store,REVISION)
    transfer=Transfer(coding,LESSONS,reviews.ids)
    limiter=RateLimiter()
    latency=LatencyTracker()
    gz_cache=GzipCache()
    idem_cache=IdempotencyCache()
    log_enabled=os.environ.get('CQ_LOG','0')=='1'
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def _req_id(self):
            cached = getattr(self, '_current_req_id', None)
            if cached:
                return cached
            raw = self.headers.get('X-Request-ID', '').strip()
            rid = raw if _REQ_ID_RE.fullmatch(raw) else uuid.uuid4().hex[:16]
            self._current_req_id = rid
            return rid
        def _log_request(self, status, start_t, path):
            ms = round((time.perf_counter() - start_t) * 1000, 2)
            latency.record(ms)
            if log_enabled:
                _http_log.info(json.dumps(redact_dict({
                    'ts': datetime.now(timezone.utc).isoformat(),
                    'request_id': self._req_id(),
                    'method': self.command,
                    'path': path,
                    'status': status,
                    'ms': ms,
                    'p95_ms': latency.p95(),
                })))
        def _session(self):
            cookies = parse_cookies(self.headers.get('Cookie', ''))
            raw = cookies.get(SESSION_COOKIE, '')
            return auth.resolve_session(raw), raw
        def _client_key(self, session=None):
            if session:
                return f"u:{session['id']}"
            return f"ip:{self.client_address[0]}"
        def send_data(self, data, status=200, content_type='application/json; charset=utf-8', cacheable=False, extra_headers=None, cache_key=None):
            if not isinstance(data,bytes): data=json.dumps(data,ensure_ascii=False).encode()
            csp="default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; img-src 'self' data:; connect-src 'self'; frame-src 'self'; manifest-src 'self'; worker-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
            etag=None
            rid=self._req_id()
            enc_hdr=self.headers.get('Accept-Encoding','')
            accept_br=_brotli is not None and 'br' in enc_hdr and not content_type.startswith('image/')
            accept_gz='gzip' in enc_hdr and not content_type.startswith('image/')
            content_enc=None
            if cacheable and status==200:
                etag, data, gz_cached, br_cached = gz_cache.get_or_build(cache_key or content_type + ':' + str(len(data)) + ':' + str(hash(data[:64])), data)
                if self.headers.get('If-None-Match')==etag:
                    self.send_response(304); self.send_header('ETag',etag); self.send_header('X-Request-ID',rid); self.send_header('Cache-Control','public, max-age=300'); self.send_header('Vary','Accept-Encoding'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','no-referrer'); self.end_headers(); return
                if accept_br and br_cached is not None:
                    body=br_cached; content_enc='br'
                elif accept_gz and gz_cached is not None:
                    body=gz_cached; content_enc='gzip'
                else:
                    body=data
            else:
                if accept_br and len(data)>1024:
                    body=_brotli.compress(data,quality=4); content_enc='br'
                elif accept_gz and len(data)>1024:
                    body=gzip.compress(data,compresslevel=5); content_enc='gzip'
                else:
                    body=data
            self.send_response(status); self.send_header('Content-Type',content_type); self.send_header('Content-Length',str(len(body)))
            if content_enc: self.send_header('Content-Encoding',content_enc); self.send_header('Vary','Accept-Encoding')
            self.send_header('Cache-Control','public, max-age=300' if cacheable and status==200 else 'no-store')
            self.send_header('X-Request-ID',rid)
            if etag: self.send_header('ETag',etag)
            if cfg.cookie_secure:
                self.send_header('Strict-Transport-Security','max-age=31536000; includeSubDomains')
            for hk, hv in (extra_headers or ()):
                self.send_header(hk, hv)
            self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','no-referrer'); self.send_header('Content-Security-Policy',csp); self.end_headers()
            try:
                self.wfile.write(body)
            except ConnectionError:
                pass  # The browser navigated away while assets were loading.
        def valid_host(self):
            hosts=self.headers.get_all('Host', [])
            if len(hosts)!=1: return False
            return cfg.is_host_allowed(hosts[0], self.server.server_port)
        def do_GET(self):
            t0=time.perf_counter()
            if not self.valid_host():
                self._log_request(403, t0, urlsplit(self.path).path)
                return self.send_data({'error':'Invalid host'},403)
            path=urlsplit(self.path).path
            if path=='/api/health':
                res=self.send_data({'status':'ok','version':VERSION,'p95_ms':latency.p95()})
                self._log_request(200, t0, path)
                return res
            session, _ = self._session()
            if path=='/api/auth/me':
                if session:
                    return self.send_data({'authenticated':True,'auth_mode':'required' if cfg.auth_required else 'optional','user':{'id':session['id'],'username':session['username'],'role':session['role']},'csrf_token':session['csrf_token']})
                return self.send_data({'authenticated':False,'auth_mode':'required' if cfg.auth_required else 'optional','user':None,'csrf_token':None})
            if path.startswith('/api/') and cfg.auth_required and not session:
                return self.send_data({'error':'Authentication required'},401)
            uid = session['id'] if session else LOCAL_USER_ID
            if path=='/api/courses':
                qs=parse_qs(urlsplit(self.path).query)
                q=(qs.get('q',[''])[0] or '').strip().lower()
                try:
                    page=max(1,int(qs.get('page',['1'])[0]))
                    limit=max(1,min(100,int(qs.get('limit',['50'])[0])))
                except ValueError:
                    return self.send_data({'error':'Invalid pagination parameters'},400)
                items=[c for c in _COURSE_CATALOG if not q or q in (c['title']+' '+c['id']+' '+c['description']).lower()]
                total=len(items)
                start=(page-1)*limit
                sliced=items[start:start+limit]
                return self.send_data({'courses':sliced,'total':total,'page':page,'limit':limit,'total_pages':max(1,(total+limit-1)//limit)},cacheable=True,cache_key=f'/api/courses?q={q}&p={page}&l={limit}')
            if path.startswith('/api/courses/'):
                cid=path[len('/api/courses/'):].strip('/')
                course_obj=_PUBLIC_COURSES_BY_ID.get(cid)
                if not course_obj: return self.send_data({'error':'Course not found'},404)
                return self.send_data(course_obj,cacheable=True,cache_key=f'/api/courses/{cid}')
            if path.startswith('/api/lessons/'):
                lid=path[len('/api/lessons/'):].strip('/')
                lesson_obj=_PUBLIC_LESSONS_BY_ID.get(lid)
                if not lesson_obj: return self.send_data({'error':'Lesson not found'},404)
                return self.send_data(lesson_obj,cacheable=True,cache_key=f'/api/lessons/{lid}')
            if path=='/api/state':
                state=store.state(uid); solutions={i:{'answer':LESSONS[i]['answer'],'explanation':LESSONS[i]['solution']} for i,p in state.items() if p['revealed'] and i in LESSONS}
                return self.send_data({'version':VERSION,'progress':state,'solutions':solutions,'coding_progress':coding.state() if uid==LOCAL_USER_ID else {},
                                       'review_state':reviews.state() if uid==LOCAL_USER_ID else {'today':None,'cards':{}},
                                       'auth_mode':'required' if cfg.auth_required else 'optional',
                                       'user':{'id':session['id'],'username':session['username'],'role':session['role']} if session else None,
                                       'windows_execution':sys.platform=='win32' and coding.readiness().get('enabled',False),
                                       'windows_direct':sys.platform=='win32' and coding.readiness().get('direct',False)})
            if path=='/api/bootstrap':
                state=store.state(uid); solutions={i:{'answer':LESSONS[i]['answer'],'explanation':LESSONS[i]['solution']} for i,p in state.items() if p['revealed'] and i in LESSONS}
                res=self.send_data({'version':VERSION,'courses':_PUBLIC_COURSES,'progress':state,'solutions':solutions,'coding':_PUBLIC_EXERCISES,'coding_progress':coding.state() if uid==LOCAL_USER_ID else {},'revision':REVISION,
                                       'review_state':reviews.state() if uid==LOCAL_USER_ID else {'today':None,'cards':{}},
                                       'auth_mode':'required' if cfg.auth_required else 'optional',
                                       'user':{'id':session['id'],'username':session['username'],'role':session['role']} if session else None,
                                       'windows_execution':sys.platform=='win32' and coding.readiness().get('enabled',False),
                                       'windows_direct':sys.platform=='win32' and coding.readiness().get('direct',False)})
                self._log_request(200, t0, path)
                return res
            if path=='/api/revision/export':
                return self.send_data({'format':'codequest-revision-v1', **reviews.state()})
            if path=='/api/adventure': return self.send_data(adventure.state())
            if path=='/api/mentor/status': return self.send_data(mentor.model.status())
            if path=='/api/workshop': return self.send_data(workshop.listing())
            if path=='/api/runtime':
                refresh=parse_qs(urlsplit(self.path).query).get('refresh',['0'])[0]=='1'
                return self.send_data(coding.readiness(refresh=refresh))
            if path=='/api/profile':
                if (cfg.auth_required or session) and (not session or session['role']!='admin'):
                    return self.send_data({'error':'Admin role required for global export'},403)
                return self.send_data(transfer.export())
            assets={'/':('index.html','text/html'),'/app.js':('app.js','text/javascript'),'/styles.css':('styles.css','text/css'),'/favicon.svg':('favicon.svg','image/svg+xml'),'/manifest.json':('manifest.json','application/manifest+json'),'/icons.js':('icons.js','text/javascript'),'/sw.js':('sw.js','text/javascript'),'/theme-init.js':('theme-init.js','text/javascript'),'/liquid.js':('liquid.js','text/javascript'),'/course-transition.js':('course-transition.js','text/javascript'),'/scene3d.js':('scene3d.js','text/javascript'),'/vendor/three.module.min.js':('vendor/three.module.min.js','text/javascript')}
            if path=='/og-preview.png':
                return self.send_data((ROOT/'static'/'og-preview.png').read_bytes(),content_type='image/png',cacheable=True,cache_key='/og-preview.png')
            if path in ('/datasets/sales.csv','/datasets/study-hours.csv'):
                return self.send_data((ROOT/'static'/path.lstrip('/')).read_bytes(),content_type='text/csv; charset=utf-8',cacheable=True)
            for name in ('vendor/codemirror.js','editor.js','profile.js','runs.js','articles.json','datasets.json'):
                assets['/'+name]=(name,'application/json' if name.endswith('.json') else 'text/javascript')
            if path in assets:
                name,ct=assets[path]; raw=(ROOT/'static'/name).read_bytes(); return self.send_data(raw,content_type=ct+'; charset=utf-8',cacheable=path not in ('/','/sw.js'),cache_key=path)
            self.send_data({'error':'Not found'},404)
        def do_POST(self):
            origins=self.headers.get_all('Origin', [])
            if not self.valid_host() or len(origins)>1 or (origins and not cfg.is_origin_allowed(origins[0], self.headers['Host'])):
                return self.send_data({'error':'Invalid origin'},403)
            path=urlsplit(self.path).path
            if path not in ('/api/auth/register','/api/auth/login','/api/auth/logout','/api/action','/api/revision','/api/code/action','/api/code/start','/api/code/poll','/api/code/stop','/api/workshop/action','/api/workshop/run','/api/workshop/start','/api/profile','/api/profile/reset','/api/mentor/ask','/api/adventure/action'): return self.send_data({'error':'Not found'},404)
            if self.headers.get_content_type()!='application/json': return self.send_data({'error':'Expected JSON'},415)
            session, raw_token = self._session()
            # Rate limiting on auth, code execution, and mentor endpoints
            if path in ('/api/auth/register','/api/auth/login'):
                ok, retry = limiter.allow('auth', self._client_key())
                if not ok: return self.send_data({'error':'Too many attempts. Try again shortly.'},429,extra_headers=[('Retry-After',str(retry))])
            elif path in ('/api/code/start','/api/workshop/start','/api/workshop/run'):
                ok, retry = limiter.allow('code', self._client_key(session))
                if not ok: return self.send_data({'error':'Rate limit exceeded for code runs.'},429,extra_headers=[('Retry-After',str(retry))])
            elif path=='/api/mentor/ask':
                ok, retry = limiter.allow('mentor', self._client_key(session))
                if not ok: return self.send_data({'error':'Rate limit exceeded for mentor requests.'},429,extra_headers=[('Retry-After',str(retry))])
            # Auth gate for non-auth endpoints when CQ_AUTH_MODE=required
            is_auth_route = path in ('/api/auth/register','/api/auth/login','/api/auth/logout')
            if not is_auth_route and cfg.auth_required and not session:
                return self.send_data({'error':'Authentication required'},401)
            # CSRF verification for authenticated state-changing requests
            if session and path not in ('/api/auth/login','/api/auth/register'):
                if not auth.verify_csrf(session, self.headers.get('X-CSRF-Token','')):
                    return self.send_data({'error':'Invalid CSRF token'},403)
            # RBAC: export/import/reset require admin when auth is active or required
            if path in ('/api/profile','/api/profile/reset') and (cfg.auth_required or session):
                if not session or session['role']!='admin':
                    return self.send_data({'error':'Admin role required'},403)
            uid = session['id'] if session else LOCAL_USER_ID
            try:
                n=int(self.headers.get('Content-Length','0'))
                if not 0<n<=(350000 if path.startswith('/api/workshop/') else 180000): raise ValueError('Invalid request size')
                payload=json.loads(self.rfile.read(n))
                if path=='/api/auth/register':
                    user, token, csrf = auth.register(payload['username'], payload['password'])
                    return self.send_data({'user':user,'csrf_token':csrf},201,extra_headers=[('Set-Cookie',format_session_cookie(token,secure=cfg.cookie_secure))])
                if path=='/api/auth/login':
                    user, token, csrf = auth.login(payload['username'], payload['password'])
                    return self.send_data({'user':user,'csrf_token':csrf},200,extra_headers=[('Set-Cookie',format_session_cookie(token,secure=cfg.cookie_secure))])
                if path=='/api/auth/logout':
                    auth.logout(raw_token)
                    return self.send_data({'ok':True},200,extra_headers=[('Set-Cookie',clear_session_cookie(secure=cfg.cookie_secure))])
                idem_key = self.headers.get('Idempotency-Key', '').strip()
                idem_full = (uid, path, idem_key) if idem_key and path in ('/api/action','/api/revision','/api/adventure/action') and _REQ_ID_RE.fullmatch(idem_key) else None
                if idem_full:
                    cached = idem_cache.get(idem_full)
                    if cached is not None:
                        return self.send_data(cached, extra_headers=[('X-Idempotency-Replayed','1')])
                if path=='/api/action': result=store.action(payload['lesson'],payload['action'],payload.get('value'),user_id=uid)
                elif path=='/api/revision': result=reviews.change(payload)
                elif path=='/api/code/action': result=coding.change(payload['lesson'],payload['action'],payload.get('code'))
                elif path=='/api/code/start': result=coding.start(payload['lesson'],payload['mode'],payload['code'],payload.get('input',''))
                elif path=='/api/workshop/action': result=workshop.change(payload)
                elif path=='/api/profile':
                    if not isinstance(payload,dict): raise ValueError('Expected profile request')
                    result=transfer.upload(payload)
                elif path=='/api/profile/reset':
                    if not isinstance(payload,dict): raise ValueError('Expected reset request')
                    result=transfer.reset(payload)
                elif path in ('/api/workshop/start','/api/workshop/run'):
                    if not isinstance(payload,dict): raise ValueError('Expected project')
                    execute=workshop.prepare(payload)
                    result=coding.enqueue(lambda job: execute(job['cancel']), wait=path=='/api/workshop/run')
                elif path=='/api/adventure/action': result=adventure.change(payload)
                elif path=='/api/mentor/ask': result=mentor.answer(payload)
                else: result=coding.poll(payload['job'],path=='/api/code/stop')
                if idem_full:
                    idem_cache.set(idem_full, result)
                self.send_data(result)
            except (ValueError,KeyError,TypeError,sqlite3.IntegrityError,RecursionError) as e: self.send_data({'error':str(e)},400)
    srv = LocalServer((cfg.bind_host, port), Handler)
    srv._v6_server = None
    srv._v6_thread = None
    if cfg.bind_host == '127.0.0.1' and socket.has_ipv6:
        try:
            srv._v6_server = LocalServerV6(('::1', srv.server_port), Handler)
        except OSError:
            srv._v6_server = None
    interval = int(os.environ.get('CQ_BACKUP_INTERVAL_SEC', '86400'))
    srv._backup_scheduler = BackupScheduler(db_path, interval_sec=interval)
    srv._backup_scheduler.start()
    return srv

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--port',type=int,default=8765); p.add_argument('--no-browser',action='store_true'); a=p.parse_args()
    server=make_server(a.port); url=f'http://127.0.0.1:{server.server_port}'; print('CodeQuest is running at '+url+' (Ctrl+C to stop)',flush=True)
    if not a.no_browser: threading.Timer(.4,lambda:webbrowser.open(url)).start()
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
