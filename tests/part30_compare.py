"""Compare independent tick-based JS and slice-based Python models on reproducible workloads."""
import tempfile,sys,json,random,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine.workshop import TEMPLATES
lab=TEMPLATES["os-studio"]
rng=random.Random(30)
cases=[]
for i in range(100):
    jobs=[(rng.randrange(9),''.join(rng.choices("ABCD",k=rng.randint(1,10)))) for _ in range(rng.randint(1,6))]
    for cpu in ["FCFS","SJF","RR"]:
        for mem in ["LRU","FIFO"]:
            cases.append([jobs,cpu,rng.randint(1,6),rng.randint(1,5),mem])
with tempfile.TemporaryDirectory() as t:
    p=Path(t)
    (p/'solution.py').write_text(lab['solution.py'], encoding='utf-8')
    sys.path.insert(0,t)
    import solution
    source=lab['lab.js']+'\nconst cases=JSON.parse(require("fs").readFileSync(0,"utf8"));console.log(JSON.stringify(cases.map(c=>osTrace(...c))))'
    results=json.loads(subprocess.check_output(["node","-e",source],input=json.dumps(cases).encode()))
    assert len(results)==len(cases)
    for case,result in zip(cases,results):
        jobs,cpu,q,k,m=case
        ticks=solution.schedule(jobs,cpu,q)
        assert [s['owner'] for s in result['steps']]==[-1 if i is None else i for i in ticks],case
        for i,(a,s) in enumerate(jobs):
            assert ticks.count(i)==len(s) and ticks.index(i)>=a
            assert result['stats'][i]==dict(arrival=a,burst=len(s),start=ticks.index(i),end=len(ticks)-ticks[::-1].index(i))
        pages=[iter(s) for _,s in jobs]
        refs=''.join(next(pages[i]) for i in ticks if i is not None)
        assert refs==''.join(s["page"] for s in result["steps"])
        history=solution.pages(refs,k,m)
        assert history==[(s['hit'],s['frames']) for s in result['steps'] if s['owner']>=0],case
        assert result["faults"]==sum(not h for h,_ in history)
    print('PASS',len(cases),'workloads including CPU, response, completion, page order, hit flags, frame state and faults')
