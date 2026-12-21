"""Offline installation diagnostics. Uses a temporary database; never touches learner progress."""
import argparse, json, platform, sys, tempfile, threading, time, urllib.request
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import make_server
from engine.runner import readiness

def http_check():
    with tempfile.TemporaryDirectory() as d:
        server=make_server(0,Path(d)/'diagnostic.db')
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        base=f'http://127.0.0.1:{server.server_port}'
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        def req(path,body=None):
            r=urllib.request.Request(base+path,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'})
            with opener.open(r,timeout=10) as f: return f.read()
        try:
            assert b'CodeQuest' in req('/')
            assert b'function render' in req('/app.js')
            assert b'.sidebar' in req('/styles.css')
            data=json.loads(req('/api/bootstrap')); assert data['courses'] and data['coding']
            assert json.loads(req('/api/action',{'lesson':'py-hello','action':'hint'}))['progress']['hints']==1
            assert json.loads(req('/api/bootstrap'))['progress']['py-hello']['hints']==1
            return {'ok':True,'detail':'Real loopback HTTP, static assets, bootstrap, write and read-back passed.'}
        finally:
            server.shutdown();server.server_close();thread.join()

def report():
    try: http=http_check()
    except Exception as e: http={'ok':False,'detail':str(e) or type(e).__name__}
    try: runtime=readiness()
    except Exception as e: runtime={'ready':False,'detail':str(e),'languages':{}}
    return {'platform':platform.platform(),'python':platform.python_version(),'wsl_detected':'microsoft' in platform.release().lower(),'http':http,'runtime':runtime,'browser':'Not tested by this command. Use the in-app connection check and browser acceptance steps.'}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--require-runner',action='store_true');p.add_argument('--output',type=Path);a=p.parse_args();r=report();s=json.dumps(r,indent=2);print(s)
    if a.output:a.output.write_text(s+'\n',encoding='utf-8')
    sys.exit(0 if r['http']['ok'] and (not a.require_runner or (r['runtime']['ready'] and all(r['runtime']['languages'].get(k,False) for k in ('python','c','cpp','java','javascript','sql','html','css')))) else 1)
