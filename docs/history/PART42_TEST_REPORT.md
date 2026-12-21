# Part 42 · R verification

## Linux x86-64 with R 4.5.0

- 52 examples, 52 prediction questions and 184 coding cases passed twice in the isolated runtime. Reproduce with `CQ_VERIFY_R=1 python3 tests/test_part42.py` after setup.
- All 51 selected regression checks passed, covering progress, syntax errors, host file isolation, read-only system paths, grading and curriculum consistency. Previous courses received selected checks only.
- Chromium over loopback HTTP tested the simulator at 360, 768, 1366 and 1920 pixels. Tests covered step, process all, missing readings, invalid input, reset and page width. Desktop checks submitted the sensor audit solution and opened all 28 entry lessons.
- The local R module passed eight exact reports and 4,096 four-field batches. Tests verified field order, empty fields, totals, category counts and alerts.
- Both archives passed integrity checks. All non-R courses and coding exercises were compared with v0.41.

## Limits

The isolated R grader runs single-file scripts with the base package only. The stats and utils packages require startup operations blocked by the sandbox on the tested system. Graphics, extra packages and multi-file Workshop execution are outside this course. The JavaScript simulator demonstrates the audit rules. The local R lab runs separately. Windows and WSL2 were not tested. Independent project briefs require self-review.
