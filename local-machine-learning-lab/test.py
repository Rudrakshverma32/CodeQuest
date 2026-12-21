import json
from itertools import product
from pathlib import Path
from policy import audit, choose, evaluate

cases = json.loads(Path(__file__).with_name('cases.json').read_text(encoding='utf-8'))
for case in cases:
    assert audit(case['input'].strip()) == case['expected']
print('PASS',len(cases),'grader cases')
points = list(product((0,39,40,69,70,100),(0,1)))
count = 0
for batch in product(points,repeat=3):
    losses = {}
    for t in (40,70):
        losses[t] = sum((1 if not y else 0) if s>=t else 3*y for s,y in batch)
        tp,fp,tn,fn,c = evaluate(batch,t)
        assert c==losses[t] and tp+fp+tn+fn==3
        assert tp+fn==sum(y for _,y in batch)
    threshold,cost = choose(batch)
    assert cost==min(losses.values())
    if losses[40]==losses[70]:
        assert threshold==70
    valid = ','.join(f'{s}:{y}' for s,y in batch)
    for s,y in points:
        report = audit(f'{valid}/{s}:{y}')
        assert tuple(map(int,report.split()[:2])) == (threshold,cost)
        count+=1
print('PASS',count,'validation and test combinations')
