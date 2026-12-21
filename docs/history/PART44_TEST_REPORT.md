# Part 44 · Machine Learning verification

## Linux x86-64 with Python 3.13

- All 52 examples, 52 prediction snippets and 184 coding cases passed in isolation. The verifier reused identical successful runs. Concurrent scikit-learn imports initially timed out. Retrying sequentially with warmed package caches passed under the same sandbox limits. Reproduce with `CQ_VERIFY_ML=1 python3 tests/test_part44.py` after setup.
- 62 selected regression checks passed, including grading, progress persistence, unavailable dependencies, science isolation, PNG rendering and curriculum consistency. Previous courses received selected checks only.
- Chromium over HTTP checked the simulator at 360, 768, 1366 and 1920 pixels, including tied validation costs, invalid batches, changing test labels, reset, desktop submission and all 28 first lessons.
- The local policy passed nine grader cases and 20,736 validation and test combinations. On the synthetic test split, the fitted pipeline produced 19 TP, 10 FP, 15 TN and 4 FN. Cost was 22 compared with 69 for a constant negative rule.
- Both ZIPs passed integrity checks. All prior exercises and all other courses were compared with v0.43.

## Limits

The lesson grader uses standard Python for 47 exercises and the scientific Python runtime for five. The browser simulator evaluates supplied scores with JavaScript. The separate local lab trains a scikit-learn model on synthetic orders. Results do not establish real-world performance. Deep learning follows separately. Windows and WSL2 were not tested. Independent briefs require self-review.
