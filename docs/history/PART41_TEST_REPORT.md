# Part 41 · Dart verification

## Linux x86-64 with Dart 3.14.4

- 52 examples, 52 prediction questions and 187 coding cases passed twice in the isolated runtime. Reproduce with `CQ_VERIFY_DART=1 python3 tests/test_part41.py` after setup.
- All 47 selected regression checks passed, covering progress, syntax errors, host file isolation, read-only system paths, grading and curriculum consistency. Previous courses received selected checks only.
- Chromium over loopback HTTP tested the simulator at 360, 768, 1366 and 1920 pixels. Tests covered step, process all, rejected transactions, invalid input, reset and page width. Desktop checks submitted the kiosk solution and opened all 28 entry lessons.
- The standalone module passed nine exact reports and all 78,125 seven-command sequences over 1, 5, T, R and ?. Dart analysis found no issues in the lab. The test checked credit, stock, refunds, rejected operations and conservation of deposits after every command.
- Both archives passed integrity checks. All non-Dart courses and coding exercises were compared with v0.40.

## Limits

The Dart grader runs single-file Dart SDK 3.14.4 scripts. The browser simulator illustrates ASCII commands in JavaScript. The multi-file Dart lab runs separately. Flutter, package management and mobile deployment are outside this course. Windows and WSL2 were not tested. Independent project briefs require self-review.
