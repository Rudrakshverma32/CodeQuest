"""Persistent first-completion activity, calendar goals and cosmetic rewards."""
from datetime import date, timedelta

SKINS = {'sage': ('Forest sage',0), 'gold': ('Golden knight',100), 'violet': ('Arcane mage',250), 'ice': ('Frost explorer',500)}
BOSSES = [('bash-loops','Shell sentinel'),('dbms-normalization','Dependency keeper'),('os-deadlock','Resource guardian'),('se-strategy','Strategy keeper'), ('api-transaction','Transaction guardian'), ('py-counter','Word frequency guardian'), ('c-structs','Records sentinel'), ('cpp-inventory','Inventory dragon'), ('dsa-greedy','Interval overlord'), ('java-arrays','Array titan'), ('js-functions','Function phantom'), ('sql-group','Aggregation guardian'), ('html-list','Markup keeper'), ('css-box','Box model guardian'), ('ds-sales','Data observatory guardian'), ('ml-project','Model galaxy guardian'), ('dl-xor','Neural nexus guardian'), ('ai-retrieval','Archive guardian'), ('typescript-functions','Type tower guardian'), ('go-loops','Go highlands guardian'), ('php-arrays','Market guardian'), ('ruby-collections','Ruby valley guardian')]

def initialize(db):
    db.execute("CREATE TABLE IF NOT EXISTS adventure_events (kind TEXT NOT NULL CHECK(kind IN ('theory','coding')), lesson TEXT NOT NULL, day TEXT NOT NULL, PRIMARY KEY(kind,lesson))")
    db.execute("CREATE TABLE IF NOT EXISTS adventure_profile (id INTEGER PRIMARY KEY CHECK(id=1), goal INTEGER NOT NULL DEFAULT 3, skin TEXT NOT NULL DEFAULT 'sage')")
    db.execute('INSERT OR IGNORE INTO adventure_profile(id) VALUES (1)')

def record_completion(db, kind, lesson, day=None):
    # Same transaction as the first solved flag. Repeated passes cannot farm credit.
    db.execute('INSERT OR IGNORE INTO adventure_events(kind,lesson,day) VALUES (?,?,?)',(kind,lesson,(day or date.today()).isoformat()))

class Adventure:
    def __init__(self,store,courses,clock=date.today):
        self.store=store; self.courses=courses; self.clock=clock
    def snapshot(self,db):
        today=self.clock(); monday=today-timedelta(days=today.weekday()); profile=dict(db.execute('SELECT goal,skin FROM adventure_profile WHERE id=1').fetchone())
        theory={r[0] for r in db.execute('SELECT lesson FROM progress WHERE solved=1')}; coding={r[0] for r in db.execute('SELECT lesson FROM coding WHERE solved=1')}
        known={l['id'] for c in self.courses for l in c['lessons']}; theory&=known; coding&=known
        events=[(r['kind'],r['lesson'],date.fromisoformat(r['day'])) for r in db.execute('SELECT * FROM adventure_events') if r['lesson'] in known]
        days={d for _,_,d in events if d<=today}; streak=0; cursor=today if today in days else today-timedelta(days=1)
        while cursor in days: streak+=1; cursor-=timedelta(days=1)
        best=0; prev=None; run=0
        for d in sorted(days):
            run=run+1 if prev and d-prev==timedelta(days=1) else 1; best=max(best,run); prev=d
        count=lambda start,end,kind=None:sum(start<=d<=end and (kind is None or k==kind) for k,_,d in events)
        xp=25*(len(theory)+len(coding)); regions=[]
        for c in self.courses:
            ids={l['id'] for l in c['lessons']}; n=len(ids)
            chapters={}
            for l in c['lessons']: chapters.setdefault(l.get('chapter') or 'Getting started',set()).add(l['id'])
            details=[dict(title=title,total=len(group),theory=len(group&theory),coding=len(group&coding),mastered=group<=theory and group<=coding) for title,group in chapters.items()]
            regions.append(dict(id=c['id'],title=c['title'],total=n,theory=len(ids&theory),coding=len(ids&coding),mastered=bool(n and ids<=theory and ids<=coding),chapters=details))
        bosses=[dict(id=i,title=t,defeated=i in coding) for i,t in BOSSES if i in known]
        projects={l['id'] for c in self.courses for l in c['lessons'] if l.get('project')}
        badges=[('first-step','First step','Solve one theory exercise',len(theory),1),('first-code','First code','Pass one coding challenge',len(coding),1),('ten','Ten quests','Complete ten unique exercises',len(theory)+len(coding),10),('builder','Builder','Pass a project challenge',len(projects&coding),1),('three-days','Three-day explorer','Reach a three-day streak',best,3),('week','Week of learning','Reach a seven-day streak',best,7),('master','Region master','Finish both exercise types in a course',sum(r['mastered'] for r in regions),1),('boss','Boss slayer','Pass a boss challenge',sum(b['defeated'] for b in bosses),1)]
        return dict(day=today.isoformat(),week_start=monday.isoformat(),profile=profile,xp=xp,level=1+xp//100,streak=streak,best_streak=best,daily=count(today,today),weekly=count(monday,today),daily_coding=count(today,today,'coding'),weekly_goal=10,calendar=[dict(day=d.isoformat(),count=count(d,d)) for d in (today-timedelta(days=i) for i in range(13,-1,-1))],regions=regions,bosses=bosses,skins=[dict(id=i,title=t,required=x,unlocked=xp>=x) for i,(t,x) in SKINS.items()],badges=[dict(id=i,title=t,description=desc,progress=min(n,goal),goal=goal,earned=n>=goal) for i,t,desc,n,goal in badges])
    def state(self):
        with self.store.connect() as db: return self.snapshot(db)
    def change(self,payload):
        action=payload.get('action'); value=payload.get('value')
        with self.store.connect() as db:
            if action=='goal':
                if type(value) is not int or not 1<=value<=10: raise ValueError('Daily goal must be an integer from 1 to 10')
                db.execute('UPDATE adventure_profile SET goal=? WHERE id=1',(value,))
            elif action=='skin':
                if not isinstance(value,str) or value not in SKINS: raise ValueError('Unknown avatar')
                if self.snapshot(db)['xp']<SKINS[value][1]: raise ValueError('Avatar not unlocked')
                db.execute('UPDATE adventure_profile SET skin=? WHERE id=1',(value,))
            else: raise ValueError('Unknown adventure action')
            return self.snapshot(db)
