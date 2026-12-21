from audit import audit, rate, read_orders, Path
from itertools import product
import json

cases = json.loads(Path(__file__).with_name('cases.json').read_text(encoding='utf-8'))
for case in cases:
    rows = [s.split(':') for s in case['input'].strip().split(',')]
    assert audit(rows)[0] == tuple(map(int,case['expected'].split()))
print('PASS',len(cases),'grader examples')
sample = read_orders(Path(__file__).with_name('orders.csv'))
assert audit(sample)[0] == (6,3,278,128,150,2,2)
assert audit(sample,'last')[0] == (6,3,257,117,140,2,2)
assert rate(0,0)=='N/A' and rate(1,2)=='50.0%'
print('PASS both sample policies and zero denominator')
options = ['A:0:K','A:5:R','B:007:K','B:7:R','B:x:R','a:3:K','']
count = 0
for batch in product(options, repeat=5):
    rows = [r.split(':') for r in batch]
    for policy in ('first','last'):
        (n,r,g,f,net,d,b),labels = audit(rows,policy)
        assert n+d+b==5 and 0<=r<=n and net==g-f>=0
        assert b==sum(t in options[4:] for t in batch)
        for key in 'AB':
            ids = [i for i,t in enumerate(batch) if t in options[:4] and t[0]==key]
            chosen = [i for i in ids if labels[i]=='accepted']
            assert chosen == (ids[:1] if policy=='first' else ids[-1:])
        count+=1
print('PASS',count,'batch and policy combinations')
