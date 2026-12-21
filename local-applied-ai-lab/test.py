from assistant import ARTICLES, ROOT, json, route
from itertools import product

cases = json.loads((ROOT/'cases.json').read_text(encoding='utf-8'))
for case in cases:
    article,scores = route(case['input'])
    result = f"{article['action']} {article['id']} {max(scores)}" if article else 'REVIEW'
    assert result == case['expected'],case
print('PASS',len(cases),'grader cases')
words = 'size chart fit return refund policy track order delivery'.split()
count = 0
for bits in product((0,1),repeat=len(words)):
    expected = [sum(bits[j:j+3]) for j in (0,3,6)]
    high = max(expected)
    idx = expected.index(high) if high>=2 and expected.count(high)==1 else None
    selected = [w for w,take in zip(words,bits) if take]
    for q in (' '.join(selected), ' '.join(selected[::-1]), ','.join(selected*2).upper()+'!'):
        doc,scores = route(q)
        assert scores==expected
        assert doc==(ARTICLES[idx] if idx is not None else None)
        count += 1
print('PASS',count,'overlap checks over all 512 keyword subsets')
for q,answer in [('sizing measurements','A'),('EXCHANGE rules','B'),('parcel tracking','C'),('123',None),('size chart return policy',None)]:
    doc,_ = route(q,True)
    assert (doc and doc['id'])==answer
print('PASS 5 weighted retrieval checks')
