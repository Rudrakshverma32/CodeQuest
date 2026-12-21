# Part 40 · Lua verification

## Linux x86-64 with Lua 5.4.7

- 52 examples, 52 prediction questions and 185 coding cases passed twice in the isolated runtime. Reproduce with `CQ_VERIFY_LUA=1 python3 tests/test_part40.py` after setup.
- All 43 selected regression checks passed, covering progress, syntax errors, host file isolation, read-only system paths, grading and curriculum consistency. Previous courses received selected checks only.
- Chromium over loopback HTTP tested the simulator at 360, 768, 1366 and 1920 pixels. Tests covered step, process all, blocked commands, invalid input, reset and page width. Desktop checks submitted the rover solution and opened all 28 entry lessons.
- The standalone module passed nine exact reports and all 65,536 eight-command routes over L, R, C and ?. The test checked position, battery and counters after every command.
- Both archives passed integrity checks. All non-Lua courses and coding exercises were compared with v0.39.

## Limits

The Lua grader runs single-file Lua 5.4 scripts. The browser simulator illustrates ASCII commands in JavaScript. The multi-file Lua lab runs separately. Game engines, native extensions and C embedding are outside this course. Windows and WSL2 were not tested. Independent project briefs require self-review.
