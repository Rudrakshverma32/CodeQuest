"""Offline routing experiment. The only output actions are approved article references."""
import csv
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent
ARTICLES = json.loads((ROOT / 'articles.json').read_text(encoding='utf-8'))


def terms(text):
    return set(re.findall('[a-z]+', text.lower()))


def route(question, weighted=False):
    query = terms(question)
    docs = [terms(a['terms'] + (' '+a['extra'] if weighted else '')) for a in ARTICLES]
    scores = [len(query & d) for d in docs]
    if weighted:
        # Binary term frequency with smoothed inverse document frequency.
        df = Counter(w for doc in docs for w in doc)
        def weight(w):
            return 1 + math.log((1+len(docs))/(1+df[w]))
        def norm(words):
            return math.sqrt(sum(weight(w)**2 for w in sorted(words)))
        def cosine(doc):
            dot = sum(weight(w)**2 for w in sorted(query & doc))
            return dot / (norm(doc)*norm(query)) if query else 0
        scores = [cosine(d) for d in docs]
    best = max(scores)
    winners = [i for i,s in enumerate(scores) if math.isclose(s,best)]
    if best < (0.40 if weighted else 2) or len(winners)!=1:
        return None, scores
    return ARTICLES[winners[0]], scores


def evaluate():
    with (ROOT/'questions.csv').open(encoding='utf-8',newline='') as f:
        cases = list(csv.DictReader(f))
    for weighted in (False,True):
        answered = correct = exact = 0
        print('Weighted' if weighted else 'Overlap')
        for row in cases:
            article,_ = route(row['query'],weighted)
            got = article['id'] if article else 'REVIEW'
            match = got == row['expected']
            answered += bool(article)
            exact += match
            correct += bool(article) and match
            if not match:
                print(f"  {row['query']} -> {got}, expected {row['expected']}")
        precision = f'{correct/answered:.1%}' if answered else 'N/A'
        print(f"Decisions {exact}/{len(cases)}   Coverage {answered/len(cases):.1%}   Selective accuracy {precision}")


if __name__ == '__main__':
    if len(sys.argv)==1:
        evaluate()
    else:
        for weighted in (False,True):
            article,scores = route(' '.join(sys.argv[1:]),weighted)
            print('Weighted' if weighted else 'Overlap', [round(v,3) for v in scores])
            if article:
                print(article['action'], article['id'], article['answer'])
            else:
                print('REVIEW')
