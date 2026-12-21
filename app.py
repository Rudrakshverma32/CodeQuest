"""CodeQuest local server. Standard-library server with opt-in isolated coding engine."""
import argparse, gzip, hashlib, json, socket, sqlite3, sys, threading, webbrowser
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
    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()
    def state(self):
        with self.connect() as db:
            return {r['lesson']: dict(r) for r in db.execute('SELECT * FROM progress') if r['lesson'] in LESSONS}
    def action(self, ident, action, value=None):
        if ident not in LESSONS: raise ValueError('Unknown lesson')
        lesson=LESSONS[ident]
        with self.connect() as db:
            db.execute('INSERT OR IGNORE INTO progress(lesson) VALUES (?)',(ident,))
            if action=='hint':
                db.execute('UPDATE progress SET hints=MIN(hints+1,?) WHERE lesson=?',(len(lesson['hints']),ident))
            elif action=='solution': db.execute('UPDATE progress SET revealed=1 WHERE lesson=?',(ident,))
            elif action=='submit':
                if not isinstance(value,str) or len(value)>8000: raise ValueError('Invalid answer')
                correct=normalize(value)==normalize(lesson['answer'])
                if correct and db.execute('UPDATE progress SET solved=1 WHERE lesson=? AND solved=0',(ident,)).rowcount:
                    record_completion(db,'theory',ident)
                db.execute('UPDATE progress SET attempts=attempts+1, draft=? WHERE lesson=?',(value,ident))
            elif action in ('draft','notes'):
                if not isinstance(value,str) or len(value)>8000: raise ValueError('Invalid text')
                db.execute(f'UPDATE progress SET {action}=? WHERE lesson=?',(value,ident))
            elif action=='bookmark': db.execute('UPDATE progress SET bookmark=1-bookmark WHERE lesson=?',(ident,))
            else: raise ValueError('Unknown action')
            row=dict(db.execute('SELECT * FROM progress WHERE lesson=?',(ident,)).fetchone())
        result={'progress':row}
        if action=='submit': result['correct']=correct
        if row['revealed']: result['solution']={'answer':lesson['answer'],'explanation':lesson['solution']}
        return result

def public_courses():
    return [{**c,'lessons':[{k:v for k,v in l.items() if k not in ('answer','solution')} for l in c['lessons']]} for c in COURSES]

class LocalServer(ThreadingHTTPServer):
    request_queue_size = 32
    # On Windows SO_REUSEADDR can let two servers listen on the same port.
    if hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
        allow_reuse_address = False

        def server_bind(self):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            super().server_bind()


def make_server(port=8765, db_path=None):
    db_path=Path(db_path or ROOT/'data/progress.sqlite3'); db_path.parent.mkdir(parents=True,exist_ok=True)
    backup(db_path)
    store=Store(db_path); coding=Coding(store); workshop=Workshop(store); mentor=Mentor(store,LESSONS,EXERCISES); adventure=Adventure(store,COURSES)
    reviews=revision.Revision(store,REVISION)
    transfer=Transfer(coding,LESSONS,reviews.ids)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def send_data(self, data, status=200, content_type='application/json; charset=utf-8', cacheable=False):
            if not isinstance(data,bytes): data=json.dumps(data,ensure_ascii=False).encode()
            csp="default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; img-src 'self' data:; connect-src 'self'; frame-src 'self'; manifest-src 'self'; worker-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
            etag=None
            if cacheable and status==200:
                etag='W/"'+hashlib.sha1(data).hexdigest()[:16]+'"'
                if self.headers.get('If-None-Match')==etag:
                    self.send_response(304); self.send_header('ETag',etag); self.send_header('Cache-Control','public, max-age=300'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','no-referrer'); self.end_headers(); return
            use_gzip=len(data)>1024 and 'gzip' in self.headers.get('Accept-Encoding','') and not content_type.startswith('image/')
            body=gzip.compress(data,compresslevel=5) if use_gzip else data
            self.send_response(status); self.send_header('Content-Type',content_type); self.send_header('Content-Length',str(len(body)))
            if use_gzip: self.send_header('Content-Encoding','gzip'); self.send_header('Vary','Accept-Encoding')
            self.send_header('Cache-Control','public, max-age=300' if cacheable and status==200 else 'no-store')
            if etag: self.send_header('ETag',etag)
            self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','no-referrer'); self.send_header('Content-Security-Policy',csp); self.end_headers()
            try:
                self.wfile.write(body)
            except ConnectionError:
                pass  # The browser navigated away while assets were loading.
        def valid_host(self):
            hosts=self.headers.get_all('Host', [])
            return len(hosts)==1 and hosts[0] in (
                f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}')
        def do_GET(self):
            if not self.valid_host(): return self.send_data({'error':'Invalid host'},403)
            path=urlsplit(self.path).path
            if path=='/api/bootstrap':
                state=store.state(); solutions={i:{'answer':LESSONS[i]['answer'],'explanation':LESSONS[i]['solution']} for i,p in state.items() if p['revealed'] and i in LESSONS}
                return self.send_data({'version':VERSION,'courses':public_courses(),'progress':state,'solutions':solutions,'coding':public_exercises(),'coding_progress':coding.state(),'revision':REVISION,
                                       'review_state':reviews.state(),
                                       'windows_execution':sys.platform=='win32' and coding.readiness().get('enabled',False),
                                       'windows_direct':sys.platform=='win32' and coding.readiness().get('direct',False)})
            if path=='/api/revision/export':
                return self.send_data({'format':'codequest-revision-v1', **reviews.state()})
            if path=='/api/adventure': return self.send_data(adventure.state())
            if path=='/api/mentor/status': return self.send_data(mentor.model.status())
            if path=='/api/workshop': return self.send_data(workshop.listing())
            if path=='/api/runtime':
                refresh=parse_qs(urlsplit(self.path).query).get('refresh',['0'])[0]=='1'
                return self.send_data(coding.readiness(refresh=refresh))
            if path=='/api/health': return self.send_data({'status':'ok','version':VERSION})
            if path=='/api/profile': return self.send_data(transfer.export())
            assets={'/':('index.html','text/html'),'/app.js':('app.js','text/javascript'),'/styles.css':('styles.css','text/css'),'/favicon.svg':('favicon.svg','image/svg+xml'),'/manifest.json':('manifest.json','application/manifest+json'),'/icons.js':('icons.js','text/javascript'),'/sw.js':('sw.js','text/javascript'),'/theme-init.js':('theme-init.js','text/javascript'),'/liquid.js':('liquid.js','text/javascript'),'/course-transition.js':('course-transition.js','text/javascript'),'/scene3d.js':('scene3d.js','text/javascript'),'/vendor/three.module.min.js':('vendor/three.module.min.js','text/javascript')}
            if path in ('/datasets/sales.csv','/datasets/study-hours.csv'):
                return self.send_data((ROOT/'static'/path.lstrip('/')).read_bytes(),content_type='text/csv; charset=utf-8',cacheable=True)
            for name in ('vendor/codemirror.js','editor.js','profile.js','runs.js','articles.json','datasets.json'):
                assets['/'+name]=(name,'application/json' if name.endswith('.json') else 'text/javascript')
            if path in assets:
                name,ct=assets[path]; return self.send_data((ROOT/'static'/name).read_bytes(),content_type=ct+'; charset=utf-8',cacheable=path not in ('/','/sw.js'))
            self.send_data({'error':'Not found'},404)
        def do_POST(self):
            origins=self.headers.get_all('Origin', [])
            if not self.valid_host() or (origins and origins != [f'http://{self.headers["Host"]}']):
                return self.send_data({'error':'Invalid origin'},403)
            path=urlsplit(self.path).path
            if path not in ('/api/action','/api/revision','/api/code/action','/api/code/start','/api/code/poll','/api/code/stop','/api/workshop/action','/api/workshop/run','/api/workshop/start','/api/profile','/api/profile/reset','/api/mentor/ask','/api/adventure/action'): return self.send_data({'error':'Not found'},404)
            if self.headers.get_content_type()!='application/json': return self.send_data({'error':'Expected JSON'},415)
            try:
                n=int(self.headers.get('Content-Length','0'))
                if not 0<n<=(350000 if path.startswith('/api/workshop/') else 180000): raise ValueError('Invalid request size')
                payload=json.loads(self.rfile.read(n))
                if path=='/api/action': result=store.action(payload['lesson'],payload['action'],payload.get('value'))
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
                self.send_data(result)
            except (ValueError,KeyError,TypeError,sqlite3.IntegrityError,RecursionError) as e: self.send_data({'error':str(e)},400)
    return LocalServer(('127.0.0.1',port),Handler)

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--port',type=int,default=8765); p.add_argument('--no-browser',action='store_true'); a=p.parse_args()
    server=make_server(a.port); url=f'http://127.0.0.1:{server.server_port}'; print('CodeQuest is running at '+url+' (Ctrl+C to stop)',flush=True)
    if not a.no_browser: threading.Timer(.4,lambda:webbrowser.open(url)).start()
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
