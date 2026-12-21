# CodeQuest v0.17 — measured verification

Scope: 10 new original lessons (6 DSA and 4 language-specific), 10 theory questions, 10 practical challenges, 80 progressive hints, 10 revision cards and questions, 1 downloadable self-paced interview guide and a competitive-programming roadmap expansion. No database or runtime adapter changes.

## Actual results
- Isolated references: 55 distinct successful checks (20 lesson example/trace snippets and 35 coding cases). Batch 1 was interrupted by the tool time limit after 18 passes (17 Fenwick/segment/AVL checks and the Kruskal example). Batches 2 and 3 completed with 22 and 16 passes respectively, including the repeated Kruskal example. All three Part17 test methods passed in both completed batches. The judge accepted a correct Fenwick submission, rejected a deliberately incorrect submission, and persisted the solved state after reopening the DB.
- Focused regression: 21 previous tests passed in `part17-regression.log`, 6 previous content tests passed in `part17-schema.log` (also includes the new Part17 content test), and the cumulative curriculum structure check passed in `part17-structure.log`: 28 distinct previous tests. Updated obsolete version/count assertions in existing test files to reflect the expanded catalogue; no functional assertions removed. Node syntax check passed.
- Chromium component workflow: actual Fenwick solution accepted (3/3 cases); hint reveal, four viewport widths (360, 768, 1366, 1920), competitive roadmap and guide download passed. It used a Python HTTP relay to the live local backend, not a direct Chromium-to-localhost connection. Direct HTTP browser navigation was not retested (blocked in prior releases). Screenshot captured from actual Chromium run.
- Prior release totals plus new: 318 snippets and 464 coding cases verified across releases. 478 total case definitions include 14 unverified study-preview cases. Full historical reference suite was not rerun. Windows/WSL2, actual Ollama inference and an independent security audit remain unverified. Six study-only languages remain disabled.
- No timed contest system, separate chapter examination engine, new capstone or new algorithm visualizer was implemented in this release. The interview guide is self-paced and references existing assessment/coding features. Courses remain partial.

## Reproduction
`CQ_PART17_IDS='dsa-fenwick dsa-segment dsa-avl' python -m unittest discover -s tests -p test_part17.py -v` (select smaller batches as necessary; unset to test every new exercise).

`python tests/part17_browser_test.py --component` (requires Playwright and Chromium); omit `--component` to try direct localhost. Back up the existing progress database before upgrading.
