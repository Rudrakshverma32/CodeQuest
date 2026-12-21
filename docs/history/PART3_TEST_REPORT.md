# Part 3 verification — v0.3.0

## Actual results
- Core regression suite: 7/7 passed (`part3-core.log`), including all 64 example and prediction programs, HTTP routes, notes, bookmarks, XP-related progress and input validation.
- Coding suite: 7/7 passed (`part3-coding.log`), including all 99 reference cases across 32 challenges in the real Linux isolated runner; runtime/compiler errors, cancellation, infinite loop and output bounds, filesystem/network checks and persistent submissions.
- Content suite: 2/2 passed (`part3-content.log`), verifying curriculum structure and independently executing 64 lesson snippets and 99 coding cases with installed interpreters/compilers. The first concurrent content run timed out; the rerun passed using system Python and a longer trusted-reference-only timeout. The learner execution time limits were not changed.
- Original standalone Chromium UI regression: passed (`part3-ui.log`); four viewport widths, notes, answers, hints, bookmarks, theme and navigation.
- Expanded Chromium coding/project UI: passed (`part3-project-ui.log`), including code run/submit/stop, hint/solution controls, save/reset/download/clear, XP, project library, project brief, accepted expense report, DSA course and coding links, and four viewport widths. Actual screenshots: projects.png and dsa-course.png.
- JavaScript syntax check: passed (`node --check static/app.js`).

## Scope and limitations
Browser tests use a standalone Chromium DOM with a real backend bridge; HTTP backend routes are tested separately. Full browser-over-HTTP end-to-end, real browser storage, native Windows and WSL2 have not been verified. Native Windows code execution is disabled. The sandbox is not independently audited. The four mini-projects use a single-file output-based judge, which does not enforce implementation technique. Advanced curriculum, standalone quizzes, flashcards, additional runtimes, multi-file workspace, Elite Academy and local mentor are not complete.

## Reproduction
Run from the project directory on compatible Linux:
```
python -m unittest discover -s tests -p 'test_*.py' -v
python tests/browser_test.py --component
python tests/coding_browser_test.py
```
The UI tests require installed Playwright and Chromium; the application does not. No production user database is included.
