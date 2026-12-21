import re

def parse(text):
    result = []
    for item in text.split(','):
        if not re.fullmatch('[0-9]+:[01]',item):
            raise ValueError('Expected score:label')
        score, label = map(int,item.split(':'))
        if score > 100:
            raise ValueError('Score exceeds 100')
        result.append((score,label))
    return result

def evaluate(rows, threshold):
    # Index by actual and predicted class.
    matrix = [[0,0],[0,0]]
    for score,label in rows:
        matrix[label][int(score >= threshold)] += 1
    (tn,fp),(fn,tp) = matrix
    return tp,fp,tn,fn,fp+3*fn

def choose(validation):
    costs = {t:evaluate(validation,t)[-1] for t in (40,70)}
    t = 40 if costs[40] < costs[70] else 70
    return t,costs[t]

def audit(text):
    try:
        valid,test = text.split('/')
        threshold,cost = choose(parse(valid))
        return ' '.join(map(str,(threshold,cost,*evaluate(parse(test),threshold))))
    except ValueError:
        return 'INVALID'
