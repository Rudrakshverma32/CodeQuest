# THREADLY offline support assistant

Run these commands in this directory with Python 3.10 or newer. No keys or external packages are required.

```bash
python test.py
python assistant.py
python assistant.py "Where is the size chart?"
python assistant.py "track my order"
```

The first command checks the routing rules. The second evaluates both methods on 24 labeled fictional questions. The other commands display scores in A, B, C order and show either the chosen article or REVIEW. The approved text in articles.json is illustrative. No actual account action occurs.

## Two retrieval methods

The course rule counts distinct shared terms. It needs a unique best article with at least two matches. The second method adds related terms and compares binary term-frequency vectors weighted by smoothed IDF using cosine similarity. It needs a unique score of at least 0.40. The word sets in this small corpus are disjoint, so known words share the same IDF. Unseen words increase query length without adding evidence.

| Method | Correct decisions including reviews | Coverage | Accuracy on answered queries |
|---|---:|---:|---:|
| Overlap | 15 of 24 | 33.3% | 87.5% |
| Weighted | 17 of 24 | 41.7% | 90.0% |

## Failure analysis

The overlap method routes “do not track my order” to tracking because it ignores negation. The weighted method routes “refund refund” even though the expected response is review. The weighted method changes vocabulary and scoring together, so these results do not isolate the effect of weighting. The examples are a small demonstration rather than an estimate of performance on real customer questions.

Try holding vocabulary constant across both methods. Write ten new labeled questions before changing the threshold. Evaluate them once, then inspect wrong routes and missed matches separately.
