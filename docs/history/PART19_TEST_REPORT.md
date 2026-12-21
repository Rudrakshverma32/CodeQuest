# CodeQuest v0.19 — C++17 core and applied mastery path

## Scope
- C++ path expanded from 13 to 58 lessons across 11 chapters (10 beginner, 22 intermediate, 19 advanced, 7 expert-oriented). 45 new original theory lessons, 45 practical labs, 360 new progressive hints, and 52 new revision cards/questions including seven gaps in pre-existing C++ lessons. Every C++ lesson has an associated coding challenge and revision item.
- Five independent self-assessed checkpoints (downloadable C++ mastery guide) and multi-file C++ task tracker: typed statuses, owned map, checked line parsing, deterministic pending-task ordering, tests and value semantics. The guide includes external extensions and a grading rubric. Content coverage is distinct from learner mastery.
- C remains complete for its declared C17 core/applied scope. 253 lessons, 506 paired theory/practical exercises, 2,024 progressive hints, 236 revision questions, 758 defined coding cases across 30 courses (744 verified across releases, 14 study-only cases unverified). Two scoped core courses complete; 28 other courses partial.

## Actual verification
- Full C++17 reference suite **300/300 passed in the existing isolated Linux runner**: 116 example/trace snippets plus 184 practical test cases. Includes all 13 existing lessons (65 references) and the 45 new lessons (235 references: 90 snippets, 145 coding cases). See part19-cpp-references.log.
- Four multi-file Workshop scenarios passed: independent self-test, task ordering and transitions, malformed/out-of-range inputs and extra tokens, oversized line rejection/recovery and missing/empty states. Self-tests include duplicate, capacity, tie ordering, and independent value copying. ZIP round-trip passed. Trusted native GCC C++17 build passed -Wall -Wextra -Wpedantic -Wconversion -Werror and independent TEST command.
- **29 focused tests passed**, including curriculum and real judge/persistence checks (two new tests) and 27 previous schema/backend/progress/workshop tests. Correct variant solution accepted; intentionally wrong answer rejected. Old C/C++ theory state and notes persisted after reopening SQLite. Prior course data, original C++ lesson content (except chapter labels), all old tasks and revision records verified unchanged against the exact Part 18 archive. Old count/version assertions and status expectation adjusted; no earlier functional checks removed, and no schema/runtime changes.
- Node syntax and both C/C++ pure-JS template rendering suites passed: coverage states, independent theory/coding counters, 11 chapters, guide link and Workshop template.
- Browser acceptance **not verified**: Playwright launch failed because the chromium executable was missing under /usr/lib/chromium. No screenshots or browser success claimed. Direct Python HTTP API tests passed separately. Windows/WSL2, actual Ollama, independent security review and full historical non-C++ references not rerun/verified.

## Boundaries
C++17 core/applied course coverage is complete for its stated scope. Modern C++20/23 features, production libraries, GUI/embedded/OS/network APIs, actual multi-thread testing and advanced ABI/compiler engineering require external practice. The atomic lesson is single-threaded. Checkpoints and capstone design rubric are self-assessed, while practical labs use output judging (not technique enforcement). No professional certification or guarantee of expertise.

## Reproduce
- `python -m unittest discover -s tests -p test_part19.py -v`
- `node tests/part19_render_test.js`
- `python tests/part19_browser_test.py` (requires working Chromium and Playwright; --component explicitly uses an HTTP relay).
- Back up the existing local progress database before upgrading.

## Next
Python is next in COURSE_COMPLETION_ROADMAP.md, without adding unrelated partial courses. 28 courses remain incomplete.
