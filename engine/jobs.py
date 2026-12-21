"""Bounded in-memory jobs and persistent coding progress, independent of Part 1."""
from collections import deque
import json, threading, time, uuid
from pathlib import Path
from .runner import run, result, readiness
from .adventure import record_completion
from .constraints import requirements, check_python
EXERCISES=json.loads((Path(__file__).resolve().parents[1]/'content/coding.json').read_text(encoding='utf-8'))
def public_exercises():
    public = {k:{**{a:b for a,b in v.items() if a not in ('tests','solution','explanation','hints')},'sample':v['tests'][0],'test_count':len(v['tests']),'hint_count':len(v['hints'])} for k,v in EXERCISES.items()}
    for item in public.values():
        if item.get('constraints'):
            item['requirements'] = [text for text, _ in requirements(item['constraints'])]
    return public
def normalize(s): return '\n'.join(x.rstrip() for x in s.replace('\r\n','\n').strip().split('\n'))
def html_feedback(test,actual):
    mode=test['input']
    if mode not in ('Structure','Attributes'):return 'Check the order of tags and the text in each element.'
    try:
        expected=json.loads(test['expected']); found=json.loads(actual)
        for index,(want,got) in enumerate(zip(expected,found),1):
            if want==got:continue
            if mode=='Structure':
                return f'Check nesting and text at step {index}. Expected {want[0]} {want[1]}, found {got[0]} {got[1]}.'
            for key in sorted(set(want[1])|set(got[1])):
                if want[1].get(key)!=got[1].get(key):
                    return f'Check attribute "{key}" on element {index} <{want[0]}>. '+('Remove the extra attribute.' if key not in want[1] else 'Use the value requested in the mission.')
    except (ValueError,TypeError,IndexError):pass
    return 'Check element structure and the required attributes.'

class Coding:
    def __init__(self,store):
        self.store=store; self.lock=threading.Lock(); self.pending=deque(); self.running=False; self.jobs={}; self._ready=None
        with store.connect() as db: db.execute('CREATE TABLE IF NOT EXISTS coding (lesson TEXT PRIMARY KEY, draft TEXT, solved INTEGER DEFAULT 0, attempts INTEGER DEFAULT 0, hints INTEGER DEFAULT 0, revealed INTEGER DEFAULT 0)')
    def readiness(self, refresh=False):
        with self.lock:
            if self._ready is None or refresh: self._ready=readiness()
            return self._ready
    def state(self):
        with self.store.connect() as db: rows={r['lesson']:dict(r) for r in db.execute('SELECT * FROM coding')}
        return {i:self.decorate(i,r) for i,r in rows.items() if i in EXERCISES}
    def decorate(self,i,row):
        ex=EXERCISES[i]; row=dict(row); row['visible_hints']=ex['hints'][:row['hints']]
        if row['revealed']: row['solution']=dict(code=ex['solution'],explanation=ex['explanation'])
        return row
    def change(self,i,action,code=None):
        if i not in EXERCISES: raise ValueError('Unknown coding challenge')
        with self.store.connect() as db:
            db.execute('INSERT OR IGNORE INTO coding(lesson) VALUES (?)',(i,))
            if action=='save':
                if not isinstance(code,str) or len(code.encode())>24000: raise ValueError('Invalid source')
                db.execute('UPDATE coding SET draft=? WHERE lesson=?',(code,i))
            elif action=='hint': db.execute('UPDATE coding SET hints=MIN(hints+1,?) WHERE lesson=?',(len(EXERCISES[i]['hints']),i))
            elif action=='solution': db.execute('UPDATE coding SET revealed=1 WHERE lesson=?',(i,))
            else: raise ValueError('Unknown coding action')
            return self.decorate(i,db.execute('SELECT * FROM coding WHERE lesson=?',(i,)).fetchone())
    def start(self,i,mode,code,input_text=''):
        if i not in EXERCISES or mode not in ('run','submit'): raise ValueError('Invalid coding job')
        if not isinstance(code,str) or len(code.encode())>24000 or not isinstance(input_text,str) or len(input_text.encode())>8000: raise ValueError('Invalid source or input')
        return self.enqueue(lambda job: self.worker(job,code,input_text), i, mode, code)

    def enqueue(self, task, lesson=None, mode='workshop', code=None, *, wait=False):
        with self.lock:
            for key,old in list(self.jobs.items()):
                if old['done'] and (time.monotonic()-old['finished']>600 or len(self.jobs)>=128):
                    del self.jobs[key]
            if len(self.pending)>=16:
                raise ValueError('Queue full. Stop a queued run or try again later.')
            if lesson:
                self.change(lesson,'save',code)
            ident=uuid.uuid4().hex
            job=dict(done=False,queued=True,cancel=threading.Event(),lesson=lesson,mode=mode)
            self.jobs[ident]=job
            self.pending.append((job,task))
            if not self.running:
                self.running=True
                threading.Thread(target=self.drain,daemon=True).start()
            if wait:
                job['ready']=threading.Event()
        if wait:
            job['ready'].wait()
            return job['result']
        return {'job':ident}

    def drain(self):
        while True:
            with self.lock:
                if not self.pending:
                    self.running=False
                    return
                job,task=self.pending.popleft()
                job['queued']=False
            try:
                response=task(job)
            except Exception as exc:
                response=result('Sandbox Error',str(exc))
            with self.lock:
                job.update(done=True,result=response,finished=time.monotonic())
                if 'ready' in job:
                    job['ready'].set()

    def worker(self,job,code,input_text):
        i=job['lesson']; ex=EXERCISES[i]; mode=job['mode']; cancel=job['cancel']
        cancel.grading=(mode=='submit')
        try:
            if mode=='run': r=run(ex.get('runtime',ex['language']),code,input_text,cancel)
            else:
                total=len(ex['tests']); passed=0; r=result('Accepted')
                for j,test in enumerate(ex['tests']):
                    x=run(ex.get('runtime',ex['language']),code,test['input'],cancel)
                    if x['status']!='OK':
                        if ex['language']=='html' and j and x['status']=='Runtime Error':
                            r=result('Wrong Answer',x['stderr'] or 'Check your closing tags.')
                        else:r=x if j==0 else result(x['status'],'A hidden case did not finish successfully.')
                        break
                    if normalize(x['stdout'])!=normalize(test['expected']):
                        r=result('Wrong Answer',html_feedback(test,x['stdout']) if ex['language']=='html' else ['Check selectors, grouping and rule order.','Check property names and declaration order.','Check values, units and punctuation in the full report.'][j] if ex['language']=='css' else 'Output differs from expected.');
                        if j==0: r.update(stdout=x['stdout'],expected=test['expected'])
                        break
                    passed+=1
                if r['status']=='Accepted' and ex['language']=='python' and ex.get('constraints'):
                    issues = check_python(code, ex['constraints'])
                    if issues:
                        r = result('Wrong Answer', 'Output matched. ' + ' '.join(issues))
                r.update(passed=passed,total=total)
                if r['status'] not in ('Cancelled','Unavailable','Sandbox Error','Invalid Request'):
                    with self.store.connect() as db:
                        db.execute('UPDATE coding SET attempts=attempts+1 WHERE lesson=?',(i,))
                        if r['status']=='Accepted' and db.execute('UPDATE coding SET solved=1 WHERE lesson=? AND solved=0',(i,)).rowcount:
                            record_completion(db,'coding',i)
            r['progress']=self.state().get(i,{})
        except Exception as e: r=result('Sandbox Error',str(e))
        # Release per-submission Windows approval and build data immediately.
        for name in ('desktop_approved','compiled_program'):
            if hasattr(cancel,name): delattr(cancel,name)
        return r
    def poll(self,ident,stop=False):
        with self.lock:
            j=self.jobs.get(ident)
            if j is None: raise ValueError('Unknown or expired job')
            if stop and not j['done']:
                j['cancel'].set()
                if j['queued']:
                    self.pending=deque(pair for pair in self.pending if pair[0] is not j)
                    j.update(done=True,queued=False,result=result('Cancelled'),finished=time.monotonic())
                    if 'ready' in j:
                        j['ready'].set()
            return {'queued':j['queued'],'done':j['done'],**({'result':j['result']} if j['done'] else {})}
