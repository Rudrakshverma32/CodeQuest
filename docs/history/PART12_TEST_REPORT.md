# Part 12 — measured verification

Release 0.12.0. Source derived from Part 11 ZIP. No existing course IDs removed, runner unchanged. All tests used temporary databases.

## New curriculum
12 lessons, 24 exercises (12 theory, 12 coding), 96 hints, 12 flashcards/assessments. All 24 new reference snippets and 36 new coding cases passed isolated execution with actual Python, GCC, G++ or Node. `part12-tests.log` records 49 consecutive reference successes and two passed test methods before the tool time limit interrupted the process. `part12-reference-final.log` records the last three lessons (15 successes, including four repeated checks), and completed web export test. In total 60 distinct new reference runs passed, plus content schema, library capstone and web export tests. Full cumulative old reference suites were not rerun.

## Capstones
Library: three end-to-end isolated input cases including EOF, invalid commands, duplicate IDs and borrow/return state; included two unit tests ran successfully with actual unittest. ZIP round trip verified. Browser quiz: Chromium tested correct/incorrect answers (3/3 and 0/3), reset, disabled answer buttons and Next, narrow layout. Test loads actual exported HTML/CSS/JS in a separate Chromium page with local asset contents inserted, not direct file-URL or in-app dynamic preview. Capstones are reference templates with milestones/manual rubrics, not an automatic capstone judge.

## Focused regression
`part12-regression.log`: 31/31 tests passed. Existing content structure, progress, hints, notes, HTTP/API, revision, Elite/roadmaps, diagnostics, mentor, adventure, ZIP path safety, language preview guards, and isolated filesystem/network checks. Count/version assertions updated to reflect intentional content additions (Elite 18, revision 74, health 0.12.0). No previous reference suite rerun in full. 282 coding cases and 196 snippets verified across releases, not all in Part 12. Eight study-only cases remain unverified.

## Browser
`part12-browser.log`: passed component workflow via real HTTP relay. Tested Elite filter, Dijkstra actual submission, hint reveal, guide download, real library template execution, exported quiz ZIP content, and four viewport widths. Actual screenshots in docs. `part12-direct-browser.log`: direct Chromium navigation failed with net::ERR_BLOCKED_BY_ADMINISTRATOR. This is not a direct browser integration pass. Windows/WSL2 and actual Ollama model inference remain unverified. No new runtime adapters. Existing sandbox is not independently audited.

## Reproduce
From the project directory run `python tests/test_part12.py` (allow more than a minute), or `CQ_PART12_REFERENCE_IDS='dsa-dijkstra dsa-knapsack js-closure' python tests/test_part12.py Part12.test_references` for a subset. `python tests/part12_browser_test.py` performs direct HTTP browser acceptance; add `--component` only for restricted development environments. Playwright and Chromium are optional test dependencies. See LANGUAGE_SETUP.md and WINDOWS_SETUP.md for runtime setup.
