# Part 45 · Deep Learning verification

## Linux x86-64 with Python 3.13

- All 52 examples, 52 prediction snippets and 173 coding cases passed in isolation. The verifier reused identical successful runs. Reproduce with `CQ_VERIFY_DL=1 python3 tests/test_part45.py` after setup.
- 67 selected regression checks passed, including grading, progress persistence, unavailable dependencies, science isolation, PNG rendering and curriculum consistency. Previous courses received selected checks only.
- Chromium over HTTP tested the simulator at widths 360, 768, 1366 and 1920, including a gate change, zero preactivation, invalid range, reset, desktop submission and all 28 first lessons.
- The local NumPy lab compared 217 analytical derivatives with centered differences. Maximum absolute discrepancy was below 2e-11. Both widths reduced validation loss and restored their selected checkpoints. Width 8 achieved 99% on 200 held-out synthetic bar images. This result only describes the supplied generator.
- Both ZIPs passed integrity checks. All prior exercises and all other courses were compared with v0.44.

## Limits

The grader uses ordinary Python for 49 exercises and the scientific Python runtime for three. The browser simulator traces a single ReLU training step in JavaScript. The separate local lab trains a NumPy model on synthetic images. GPU training, deployment and framework projects are outside this course. Windows and WSL2 were not tested. Independent briefs require self-review.
