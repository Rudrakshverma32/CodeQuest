# Part 2 test report — v0.2.0
Environment: Linux container, Python 3.13, GCC/G++, Chromium and Playwright. Actual user-code execution inside the namespace worker, not simulated.

| Test area | Result |
|---|---|
| Part 1 original backend suite | PASS — 7 tests |
| Part 2 coding backend tests | PASS — 6 individual tests in initial run, then reference validation separately |
| All reference solutions | PASS — 9 solutions, 28 test cases, actual execution in isolated runner |
| Errors/limits | PASS — C/C++ compilation errors, Python runtime error, infinite loop timeout, output limit |
| Isolation checks | PASS — private file, /etc/passwd, /proc/1/environ, network socket, fork, read-only runtime write |
| Job control | PASS — busy rejection and cancellation |
| Judge | PASS — sample-only answer rejected by hidden case, alternative accepted, repeat submission persisted without duplicate solved state |
| Hints and solutions | PASS — progression, no hidden cases/reference answer in public metadata |
| HTTP coding endpoints | PASS — bootstrap, readiness, actual run/poll, stdout |
| Original Chromium DOM regression | PASS — four viewports |
| New Chromium DOM workflows | PASS — 9 routes listed; run, submit, custom input, hints, solutions, save, reset, download, clear, stop, XP, four viewport widths |
| Full browser HTTP E2E | NOT VERIFIED — earlier localhost browser navigation blocked by policy; HTTP and standalone browser tests separate |
| Windows / WSL2 | NOT RUN |
| Independent security audit / full offline OS audit | NOT RUN |

The initial full unittest invocation stopped during the reference case group due to tool timeout. The six preceding coding tests had passed; the reference group was rerun separately with four parallel workers and passed. Original regression suite was rerun separately and passed. No assertion failure was reported in those tests. Raw logs are retained. The new UI test uses a direct service bridge to actual backend and compiler, not full HTTP browser transport. Do not infer untested behavior from this report.
