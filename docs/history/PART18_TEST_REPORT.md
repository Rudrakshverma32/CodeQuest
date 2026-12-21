# CodeQuest v0.18 — C core and applied mastery path

## Scope
- C path expanded from 14 to 53 lessons across 11 chapters (10 beginner, 19 intermediate, 16 advanced, 8 expert-oriented). 39 new theory and 39 new practical challenges, 312 new progressive hints, 47 new revision cards/questions (including eight gaps in older C lessons). All 53 C lessons have paired lab and revision content.
- Five independent self-assessment checkpoints in the downloadable C mastery guide; multi-file C inventory project with a separate model, parser and self-tests. Distinguish course content coverage from learner mastery. Existing course and lesson IDs are preserved; original C chapter labels were reordered for prerequisites; no destructive database or runner changes.
- 208 lessons and 416 paired theory/practical exercises across 30 courses; 613 defined coding cases (599 verified across releases, 14 study-only cases not verified). 184 revision cards/questions. One scoped core course complete, 29 partial.

## Actual verification
- Entire C reference suite: **283/283 checks passed** in the existing isolated C17 runner, comprising 106 example/trace snippets and 177 practical cases. Includes all 14 earlier lessons (70 checks) and the 39 new lessons (213 checks: 78 snippets, 135 coding cases). See part18-c-references.log.
- Three inventory Workshop scenarios passed, including TEST self-check, duplicate and insufficient stock, missing ID, invalid/out-of-range input; template ZIP round-trip passed. Separate trusted native GCC C17 build passed with -Wall -Wextra -Wpedantic -Wconversion -Werror and independent TEST command.
- 22 focused tests passed, including new curriculum and judge/persistence checks plus 20 previous tests, and six additional distinct older content/schema tests passed. Correct vector answer accepted; deliberately incorrect code rejected; progress and notes persisted after reopening DB. Previous course/lesson data and coding/revision content were compared against the exact Part 17 archive and preserved, except intentional C chapter-label reorder and advanced-level Elite visibility; no prior functional assertions removed. Older catalogue counts and version assertions reflect new release.
- Node syntax check and pure JS template rendering test passed for the new course status, dual progress counters, chapters, guide, and capstone template.
- Actual browser tests **not run successfully**: Playwright launch failed because the installed chromium launcher pointed to a missing executable. Both real DOM and direct browser-to-HTTP acceptance remain unverified in this workspace. No new browser screenshots claimed. The live Python HTTP API passed targeted tests separately.
- Windows/WSL2, independent security review, actual Ollama inference, and the full historical non-C reference suite remain unverified/not repeated. C atomics examples are single-threaded; specialist OS, network, embedded and real concurrent C tooling is outside the declared scope.

## Reproduce
`python -m unittest discover -s tests -p test_part18.py -v`
`node tests/part18_render_test.js`
`python tests/part18_browser_test.py` (requires working Chromium and Playwright; add --component only for explicit component/HTTP relay mode).
Before upgrading, back up the local progress DB and retain earlier releases.

## Next
C++ is next in COURSE_COMPLETION_ROADMAP.md. No other courses are claimed complete. Core curriculum completion is not a guarantee of professional expertise or certification; assessments and project review are self-paced and self-assessed.
