# Part 46 · Applied AI verification

## Linux x86-64 with Python 3.13

- All 52 examples, 52 prediction snippets and 192 coding cases passed in isolation. The verifier reused identical successful runs. Reproduce with `CQ_VERIFY_AI=1 python3 tests/test_part46.py` after setup.
- 72 selected regression checks passed, including grading, progress persistence, unavailable dependencies, science isolation, PNG rendering and curriculum consistency. Previous courses received selected checks only.
- Chromium over HTTP tested widths 360, 768, 1366 and 1920, scoring, abstention, punctuation, duplicate terms, ties, reset, desktop submission and all 28 first lessons and mastery guides.
- The local lab passed ten grader cases, 1,536 overlap checks across all keyword subsets and five weighted retrieval checks. On the separate 24-question demonstration set, the simple and weighted methods made 15 and 17 correct decisions respectively, including requested reviews. See the lab README for errors.
- The final catalog links 1,674 unique lesson IDs to coding exercises and revision cards. All 28 core paths are present. The 5,705 coding cases are the accumulated catalog across releases. Only the Applied AI course received complete reference verification in this release.
- Both ZIPs passed integrity checks. All prior exercises and all other courses were compared with v0.45.

## Limits

The course uses isolated Python for 51 exercises and the scientific runtime for the NumPy image exercise. The assistant retrieves approved articles using lexical rules. It can misunderstand negation and ambiguous language. It does not call a hosted model, inspect accounts or perform actions. The local lab compares two retrieval methods on fictional examples. Windows and WSL2 were not tested. Independent briefs require self-review.
