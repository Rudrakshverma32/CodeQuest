# Part 6 — test report

Build: 0.6.0. Cumulative Part 5 source preserved; content expanded from 59 to 65 lessons. All tests used temporary databases, not a learner's actual progress.

## Verified

- Linux diagnostic: actual localhost HTTP health/static files/bootstrap, write/read-back, isolated runtime smoke tests for Python, C, C++, JavaScript, Java, SQL, HTML and CSS. `part6-diagnostics.json`.
- Three new unit tests: elite content IDs and hints, roadmap references, real HTTP diagnostics. `part6-new-tests.log`.
- Two revised revision bank/version tests: pass with 33 cards and v0.6.0. `part6-revision.log`.
- Five Chromium component suites: prior dashboard/lesson, coding editor, visualizer/revision, Web Studio/language tests, new Elite Academy/roadmaps/connection check. See `part6-*-ui.log`, `part6-browser-component.log`. Screenshots are actual rendered component views. New component bridge forwards API calls over actual HTTP from Python; it does not establish browser network connectivity or browser-persistent localStorage.
- New six lessons: 12 reference snippets and 19 coding cases executed with trusted direct runtimes, all passed. A redundant sequential isolated rerun was interrupted by its tool timeout after 12 isolated cases passed; the full isolated suite covers the same cases.
- Cumulative core and isolated coding groups: 14 tests completed successfully, including 130 reference snippets and 183 isolated exercise cases. Additional content and runtime regression tests are logged in `part6-regression.log`; consult the final status below.

## Not verified / blocked

- Direct Chromium HTTP: retried, blocked by `net::ERR_BLOCKED_BY_ADMINISTRATOR` on localhost. No attempt to remove the environment policy was made. `part6-browser-http.log`.
- Native Windows and WSL2: unavailable in this environment. Launcher scripts have been authored but not executed on Windows. WSL2 kernel namespace support and Windows-to-WSL localhost forwarding still need acceptance testing. See `WINDOWS_SETUP.md` and the optional real-browser test `tests/part6_browser_test.py`.
- Security audit, exhaustive offline OS-level network audit, and final product acceptance are not completed. Native Windows execution remains disabled. The sandbox has no unsafe fallback.

## Reproduce

`python tools/diagnose.py --require-runner` (Linux/WSL with installed runtimes); `python -m unittest discover -s tests -p 'test_*.py'`; `python tests/part6_browser_test.py` (Playwright/Chromium required, direct HTTP); `python tests/part6_browser_test.py --component` (explicit component mode).

## Final regression status

The original 24-test discovery run completed: 22 passed (7 core, 7 coding, 2 curriculum, 6 additional runtime/security); two revision tests had stale expectations (27 cards and version 0.5.0), loaded before their assertions were updated. Both updated tests passed when rerun with the three new Part 6 tests (5/5, `part6-final-corrected-tests.log`). In total all 27 distinct current tests passed across these runs. A single all-green discovery run was not repeated after this expectation-only correction. All 130 direct reference snippets and all 183 coding cases also passed the independent direct curriculum validation; the full isolated coding regression passed all 183 cases. All five Chromium component suites passed. The direct browser HTTP test remains blocked, and Windows/WSL2 acceptance remains pending.
