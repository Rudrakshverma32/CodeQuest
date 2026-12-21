"""Audit one order per row and keep the input order intact."""
import csv
from pathlib import Path

def valid(row):
    if len(row) != 3:
        return False
    key, value, status = row
    return (len(key) == 1 and 'A' <= key <= 'Z' and
            1 <= len(value) <= 3 and value.isascii() and value.isdigit()
            and status in ('K','R'))

def audit(rows, policy='first'):
    if policy not in ('first','last'):
        raise ValueError('Choose first or last')
    accepted = {}
    labels = []
    for i, row in enumerate(rows):
        labels.append('invalid')
        if not valid(row):
            continue
        key = row[0]
        if key in accepted:
            if policy == 'first':
                labels[i] = 'duplicate'
                continue
            labels[accepted[key]] = 'duplicate'
        accepted[key] = i
        labels[i] = 'accepted'
    orders = [rows[i] for i in accepted.values()]
    gross = sum(int(r[1]) for r in orders)
    returns = [int(r[1]) for r in orders if r[2]=='R']
    refunds = sum(returns)
    return (len(orders),len(returns),gross,refunds,gross-refunds,
            labels.count('duplicate'),labels.count('invalid')), labels

def rate(a,b):
    return f'{100*a/b:.1f}%' if b else 'N/A'

def read_orders(path):
    with path.open(encoding='utf-8',newline='') as stream:
        reader = csv.reader(stream)
        if next(reader,None) != ['id','amount','status']:
            raise ValueError('Expected id,amount,status')
        return list(reader)

if __name__ == '__main__':
    rows = read_orders(Path(__file__).with_name('orders.csv'))
    for policy in ('first','last'):
        values, labels = audit(rows,policy)
        print(policy, *values)
        n,returned,gross,refund = values[:4]
        print('Order returns', rate(returned,n), 'Refund share',rate(refund,gross))
        for i,label in enumerate(labels,1):
            print(i,label)
