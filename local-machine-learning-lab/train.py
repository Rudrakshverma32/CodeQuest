import csv
from pathlib import Path
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from policy import choose, evaluate

def run():
    with Path(__file__).with_name('orders.csv').open(newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    if len({r['id'] for r in rows}) != len(rows):
        raise ValueError('Order IDs must be unique')
    def dataset(name):
        part = [r for r in rows if r['split']==name]
        return [[int(r[k]) for k in ('items','discount','new_size')] for r in part], [int(r['returned']) for r in part]
    X,y = dataset('train')
    model = make_pipeline(StandardScaler(),LogisticRegression(max_iter=500))
    model.fit(X,y)
    def scores(name):
        X,y = dataset(name)
        probabilities = model.predict_proba(X)[:,1]
        return [(int(round(100*p)),actual) for p,actual in zip(probabilities,y)]
    valid = scores('validation')
    threshold,cost = choose(valid)
    print('Validation costs at 40 and 70',*(evaluate(valid,t)[-1] for t in (40,70)))
    test = scores('test')
    report = evaluate(test,threshold)
    print('Policy report',threshold,cost,*report)
    print('Never flag baseline cost',3*sum(y for _,y in test))
    return threshold,cost,*report

if __name__ == '__main__':
    run()
