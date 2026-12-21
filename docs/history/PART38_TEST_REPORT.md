# Part 38 · PHP verification

## Linux x86-64 with PHP CLI 8.4.28

- All 52 examples, 52 output questions and 196 exercise cases passed in the isolated PHP runner. Each lesson has at least three exercise cases. The log records total checks per lesson. Reproduce with `CQ_VERIFY_PHP=1 python3 tests/test_part38.py` on a supported Linux installation.
- All 35 selected regression checks passed, including incorrect and accepted submissions, a syntax error, denied file and network access, saved progress, course structure and revision. Earlier courses received selected checks only.
- Chromium over loopback HTTP exercised stepping, process all, custom records, reset and horizontal overflow checks at 360, 768, 1366 and 1920 pixels. The desktop run submitted the capstone and visited all 28 entry lessons.
- The local PHP lab passed eight batches and balance checks. The browser form passed GET, POST, escaped output and layout checks at 360 and 1366 pixels. A non-scalar batch was rejected with HTTP 422.
- The build checks both ZIPs, catalog IDs and preservation of all non-PHP courses and exercises from v0.37.

## Limits

Coding exercises use PHP CLI with -n, without extensions enabled by php.ini. HTTP exercises in CodeQuest model request data as text. The separate local PHP lab runs a real form with sample data on loopback. It does not issue payments or store orders. Composer, frameworks, database integration, production hosting and multi-file PHP Workshop support are outside this path. Windows and WSL2 were not tested. Independent projects and code style require self-review.
