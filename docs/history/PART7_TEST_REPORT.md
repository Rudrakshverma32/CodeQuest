# CodeQuest Part 7 — test report

Build 0.7.0. Cumulative Part 6 project retained. All tests use temporary databases; no learner data is bundled.

## New module

- `part7-workshop-tests.log`: six automated tests passed. Covers SQLite persistence and optimistic revision conflicts; snapshots, restore, duplication and deletion; history cap; ZIP roundtrip with Unicode source text; rejection of traversal, absolute and invalid Windows paths, duplicate/colliding paths, symlinks, and oversized/non-text source; real template execution on Linux (Python, C, C++, JavaScript, guided expense summary); project filesystem/network restrictions and infinite-loop limit; actual loopback HTTP create/list/run/export/import.
- `part7-browser-rerun2.log`: Chromium component test with real HTTP relay passed. Tests project creation, actual multi-file output, syntax highlighting and line numbers, indentation, auto-save, nested file paths, moving, export, restore, duplication, deletion, importing, saved files, console and four viewport widths. Existing Coding Lab editor also renders with the new enhancements. `workshop.png` is an actual rendered component screenshot.
- The initial browser tests ran the helper module instead of the entry file due to alphabetical default selection. Corrected selection to prefer main.py/main.c/main.cpp/main.js, then reran successfully. Earlier failure logs retained.

## Earlier browser regressions

- `part7-browser_test.log`: dashboard/lessons pass.
- `part7-coding-rerun.log`: coding lab and project navigation pass. Initial runtime probe exceeded 15-second assertion during parallel testing; increased test waiting window to 45 seconds (no change to learner execution limits).
- `part7-part4-rerun.log`: algorithm visualizer and revision pass. Initial tablet navigation failure exposed footer overlapping nav; fixed sidebar overflow and reran.
- `part7-part5_browser_test.log`: new subject exercises and Web Studio pass.
- `part7-part6_browser_test.log`: Elite, journeys, diagnostics and supported coding pass.

## Not verified

- `part7-direct-browser.log`: direct browser HTTP still fails with `ERR_BLOCKED_BY_ADMINISTRATOR`. UI component relay is not direct HTTP/browser-storage verification. Python HTTP tests do use the actual server.
- Native Windows and WSL2 not available for testing here. No unsafe runner fallback. Workshop can edit/save without Linux but its Run action reports runtime unavailability on native Windows.
- This is not an independent security audit or final offline acceptance. Workspace only accepts bounded text files; no native IDE language server, arbitrary build flags, dependency installation, runtime file persistence, or manual cancellation of a Workshop run. Existing lab supports cancellation. The Workshop and Coding Lab can each run one job concurrently.

## Reproduce

`python -m unittest discover -s tests -p 'test_*.py' -v` on compatible Linux. `python tests/test_workshop.py`; `python tests/part7_browser_test.py --component` (Chromium + Playwright); omit `--component` for direct browser networking.

## Final cumulative regression

`part7-regression.log`: one complete all-green discovery run, 33/33 tests in 312.931 seconds. This includes 27 previous tests plus six Workshop tests, all 130 reference snippets and all 183 isolated coding test cases. Independent direct reference checks also passed. All six Chromium component suites passed across the documented runs. Earlier failed attempts are retained for transparency.
