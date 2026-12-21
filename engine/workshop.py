"""Local multi-file projects: bounded text-only ZIPs, SQLite revisions, no host extraction."""
import base64, binascii, io, json, re, sqlite3, threading, uuid, zipfile
from pathlib import PurePosixPath
from .runner import run
ENTRY_LANGUAGES={'.sh':'bash','.py':'python','.c':'c','.cpp':'cpp','.js':'javascript','.ts':'typescript','.java':'java'}
MAX_FILES=32
MAX_BYTES=96000
MAX_ZIP=160000
EXTS={'.sh','.py','.c','.cpp','.h','.hpp','.js','.ts','.java','.txt','.md','.json','.html','.css','.sql'}
RESERVED={'CON','PRN','AUX','NUL',*(f'COM{i}' for i in range(10)),*(f'LPT{i}' for i in range(10))}

def validate_files(files):
    if not isinstance(files,dict) or not 1<=len(files)<=MAX_FILES: raise ValueError('Projects must contain 1–32 text files.')
    total=0; seen=set()
    for name,source in files.items():
        if not isinstance(name,str) or len(name)>160 or not all(re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_. -]{0,59}',part) and not part.endswith(('.', ' ')) and part.split('.')[0].rstrip().upper() not in RESERVED for part in name.split('/')) or PurePosixPath(name).suffix.lower() not in EXTS:
            raise ValueError('Invalid project path: '+str(name)[:160])
        if name.casefold() in seen: raise ValueError('Duplicate path (case insensitive).')
        seen.add(name.casefold())
        if not isinstance(source,str) or '\x00' in source: raise ValueError('Only UTF-8 text files are supported.')
        try: size=len(source.encode('utf-8'))
        except UnicodeError: raise ValueError('Invalid Unicode text.')
        if size>24000: raise ValueError('Individual file exceeds 24 KB.')
        total+=size
    for name in seen:
        parts=name.split('/')
        if any('/'.join(parts[:i]) in seen for i in range(1,len(parts))): raise ValueError('File and folder paths collide.')
    if total>MAX_BYTES: raise ValueError('Project exceeds 96 KB of source.')
    return files

def valid_name(name):
    if not isinstance(name,str) or not name.strip() or len(name)>80 or any(ord(c)<32 for c in name): raise ValueError('Enter a project name (1–80 characters).')
    return name.strip()

def unpack_zip(encoded):
    if not isinstance(encoded,str) or len(encoded)>MAX_ZIP*2: raise ValueError('ZIP is too large.')
    try:
        raw=base64.b64decode(encoded,validate=True)
        if len(raw)>MAX_ZIP: raise ValueError('ZIP is too large.')
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            items=z.infolist()
            if len(items)>128: raise ValueError('Too many ZIP entries.')
            files={}; total=0
            for i in items:
                if i.orig_filename != i.filename or '\\' in i.filename:
                    raise ValueError('Invalid ZIP path.')
                if i.is_dir(): continue
                if (i.external_attr>>16)&0o170000 not in (0,0o100000): raise ValueError('ZIP contains a non-regular file.')
                if i.file_size>24000 or i.filename in files or len(files)>=MAX_FILES: raise ValueError('ZIP contains oversized or duplicate files.')
                total+=i.file_size
                if total>MAX_BYTES: raise ValueError('ZIP exceeds source size limit.')
                with z.open(i) as f: files[i.filename]=f.read(24001).decode('utf-8')
            return validate_files(files)
    except (zipfile.BadZipFile,binascii.Error,UnicodeError,RuntimeError,NotImplementedError,OSError) as e: raise ValueError('Invalid text ZIP: '+str(e)) from e

def pack_zip(files):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for k,v in sorted(validate_files(files).items()): z.writestr(k,v)
    return base64.b64encode(buf.getvalue()).decode('ascii')

TEMPLATES={
'python':{'main.py':'from helpers import greet\n\nprint(greet(input().strip()))\n','helpers.py':'def greet(name):\n    return "Hello, " + name\n','README.md':'# Python project\nRun main.py with a name as input.\n'},
'c':{'main.c':'#include <stdio.h>\n#include "maths.h"\nint main(void) { printf("%d\\n", add(2, 3)); return 0; }\n','maths.h':'int add(int a, int b);\n','maths.c':'#include "maths.h"\nint add(int a, int b) { return a + b; }\n'},
'cpp':{'main.cpp':'#include <iostream>\n#include "maths.hpp"\nint main() { std::cout << add(2, 3) << "\\n"; }\n','maths.hpp':'int add(int a, int b);\n','maths.cpp':'#include "maths.hpp"\nint add(int a, int b) { return a + b; }\n'},
'javascript':{'main.js':'const { greet } = require("./helpers.js");\nconsole.log(greet("Quest"));\n','helpers.js':'exports.greet = name => "Hello, " + name;\n'},
'web':{'index.html':'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><link rel="stylesheet" href="style.css"><title>My project</title></head><body><h1>Hello, Quest!</h1></body></html>\n','style.css':'body { font-family: sans-serif; color: #5430a0; }\n'},
'budget':{'main.py':'from budget import summary\n\namounts = [int(x) for x in input().split()]\nprint(summary(amounts))\n','budget.py':'def summary(amounts):\n    return f"Total: {sum(amounts)}; Count: {len(amounts)}"\n','README.md':'# Expense summary\nRun main.py with 10 20 30. Expect Total: 60; Count: 3.\n\nMilestones: validate negative values, add categories, and write tests.\n'},
'blank':{'README.md':'# My project\n'} }

from .capstones import CAPSTONES
TEMPLATES.update(CAPSTONES)

class Workshop:
    def __init__(self,store):
        self.store=store; self.run_lock=threading.Lock()
        with store.connect() as db:
            db.execute('CREATE TABLE IF NOT EXISTS workshop (id TEXT PRIMARY KEY,name TEXT NOT NULL,files TEXT NOT NULL,rev INTEGER NOT NULL DEFAULT 1,updated TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)')
            db.execute('CREATE TABLE IF NOT EXISTS workshop_versions (id TEXT PRIMARY KEY,project TEXT NOT NULL,name TEXT NOT NULL,files TEXT NOT NULL,created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)')
    def listing(self):
        with self.store.connect() as db: return {'projects':[dict(r) for r in db.execute('SELECT id,name,rev,updated FROM workshop ORDER BY updated DESC,id')]}
    def row(self,db,ident):
        row=db.execute('SELECT * FROM workshop WHERE id=?',(ident,)).fetchone()
        if not row: raise ValueError('Project not found.')
        return row
    def get(self,ident):
        with self.store.connect() as db:
            row=dict(self.row(db,ident)); row['files']=json.loads(row['files']); row['versions']=[dict(r) for r in db.execute('SELECT id,created FROM workshop_versions WHERE project=? ORDER BY rowid DESC',(ident,))]; return row
    def create(self,name,files):
        name=valid_name(name); files=validate_files(files); ident=uuid.uuid4().hex
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            if db.execute('SELECT COUNT(*) FROM workshop').fetchone()[0]>=100: raise ValueError('Project limit reached (100).')
            db.execute('INSERT INTO workshop(id,name,files) VALUES(?,?,?)',(ident,name,json.dumps(files,ensure_ascii=False)))
        return self.get(ident)
    def change(self,p):
        action=p['action']; ident=p.get('id')
        if action=='create': return self.create(p['name'],TEMPLATES[p['template']])
        if action=='import': return self.create(p['name'],unpack_zip(p['zip']))
        if action=='get': return self.get(ident)
        if action=='export': return {'zip':pack_zip(self.get(ident)['files'])}
        if action=='duplicate': return self.create(p['name'],self.get(ident)['files'])
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE'); row=self.row(db,ident)
            if type(p.get('rev')) is not int or p['rev']!=row['rev']: raise ValueError('Project changed in another session. Reopen it before saving.')
            if action=='delete':
                db.execute('DELETE FROM workshop_versions WHERE project=?',(ident,)); db.execute('DELETE FROM workshop WHERE id=?',(ident,)); return {'deleted':True}
            if action=='save':
                name=valid_name(p['name']); files=json.dumps(validate_files(p['files']),ensure_ascii=False)
                db.execute('UPDATE workshop SET name=?,files=?,rev=rev+1,updated=CURRENT_TIMESTAMP WHERE id=?',(name,files,ident))
            elif action=='snapshot':
                db.execute('INSERT INTO workshop_versions(id,project,name,files) VALUES(?,?,?,?)',(uuid.uuid4().hex,ident,row['name'],row['files']))
                db.execute('DELETE FROM workshop_versions WHERE project=? AND id NOT IN (SELECT id FROM workshop_versions WHERE project=? ORDER BY rowid DESC LIMIT 10)',(ident,ident))
            elif action=='restore':
                v=db.execute('SELECT * FROM workshop_versions WHERE project=? AND id=?',(ident,p['version'])).fetchone()
                if not v: raise ValueError('Version not found.')
                db.execute('UPDATE workshop SET name=?,files=?,rev=rev+1,updated=CURRENT_TIMESTAMP WHERE id=?',(v['name'],v['files'],ident))
            else: raise ValueError('Unknown workshop action.')
        return self.get(ident)
    def prepare(self,p):
        files=validate_files(p['files']); entry=p['entry']; lang=ENTRY_LANGUAGES.get(PurePosixPath(entry).suffix) if isinstance(entry,str) else None
        if entry not in files or not lang or (lang=='java' and entry!='Main.java') or (lang=='typescript' and entry!='main.ts'): raise ValueError('Choose a Bash, Python, C, C++, JavaScript entry root main.ts or root Main.java.')
        stdin=p.get('input','')
        if not isinstance(stdin,str) or len(stdin.encode())>8000:
            raise ValueError('Invalid input')
        def execute(cancel):
            with self.run_lock:
                return run(lang,files[entry],stdin,cancel,files=files,entry=entry)
        return execute

    def execute(self,p,cancel=None):
        return self.prepare(p)(cancel)
