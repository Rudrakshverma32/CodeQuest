# CodeQuest Part 20 — Test report (v0.20.0)

## Release scope
Cumulative upgrade of the exact Part 19 archive (SHA-256 `1d342f4aafcd50f61ebfd40ab40cfc9bc83614a149a153828b0059fa7ee68659`). This release focuses on Python, not adding new courses. Python now has 71 lessons in nine chapters: 14 beginner, 32 intermediate, 18 advanced, 7 expert. It adds 50 theory/practice pairs, 159 coding cases, 60 revision items (50 new + 10 prior gaps), one original mastery guide with five self-assessed checkpoints, a multi-file study log capstone and external practice guide. Every Python lesson has its own revision item. The declared complete scope is Python 3 core and applied standard-library programming, not universal professional expertise. C and C++ remain complete for their respective scopes; 27 courses remain partial.

## Verification results

| Test | Result |
|---|---|
| All Python teaching examples and output traces | 142/142 passed |
| All Python reference practical cases | 224/224 passed (159 new, 65 retained) |
| Total isolated Python reference checks | 366/366 passed (259 new, 107 retained) |
| Focused regression suite | 30/30 methods passed |
| New study log Workshop cases | 4/4 passed |
| Study log standalone unit tests | 4/4 passed |
| JS template rendering | Part 18, 19 and 20 assertions passed |
| Prior content preservation | Passed comparison against Part 19 archive |
| Actual browser launch | Blocked: Chromium wrapper present but executable missing |
| Real asyncio within lab | Not supported: socketpair denied |

Python 3.13.5 isolated Linux runtime used for reference execution. Reference verification uses the actual runner and normalized expected stdout, not mock output. On the first test pass, 13 blank-input fixtures failed because they passed an empty string (EOF), not a blank line. Inputs were corrected to include a newline, the full suite rerun and passed. The final run also verifies normalization of integer tokens in the slicing exercise. See `part20-python-references.log` (initial) and `part20-python-references-final.log` (final).

Focused regression includes curriculum schema/coverage and legacy course status, progress and real code judge acceptance/rejection, persistence, HTTP/bootstrap, revision, adventure, Workshop ZIP/version functions and selected content checks. This is not a rerun of every previous runtime check. See `part20-regression.log`.

The new Workshop capstone tests in-memory project creation/export roundtrip, valid/invalid commands, duplicate and missing IDs, grouped totals, deterministic JSON, oversized input and the trusted internal TEST command. Standalone tests also check record validation, transitions, capacity and atomic JSON import. See `part20-capstone.log` and `part20-capstone-unit.log`.

Node template tests check course coverage badges, dual counters, chapter headings, mastery guide and Workshop template. They do not verify live browser behavior or layout. The direct browser test was attempted, but Chromium could not start: `/usr/lib/chromium/chromium` missing. See `part20-direct-browser.log` and `part20-render.log`. No current browser screenshots are represented as verified.

## Backward compatibility
Compared with exact Part 19: all 29 other course objects are unchanged, all 21 existing Python lessons retained with only chapter labels/order adjusted, all 253 existing practical definitions unchanged, and all 236 previous revision records preserved. Stable lesson IDs, existing APIs, runner adapters and DB schema retained. Back up the existing database before upgrading. No new application dependency is required by the core Python expansion.

## Limitations
Real threading, multiprocessing, networking, event-loop socketpair use, external dependencies, advanced framework work and deployment are external practice; never weaken the sandbox to make them work. The new capstone is a guided reference project with tests and a manual rubric, not an automatically graded full project. Five mastery checkpoints are self-assessed, and output comparison cannot establish that a learner used the required technique. No formal or professional certification. The complete historical reference suite, Windows/WSL2 acceptance, actual local Ollama inference, live browser HTTP and independent security audit remain unverified. Read PYTHON_EXTERNAL_PRACTICE.md and KNOWN_LIMITATIONS.md.

## Cumulative counts
30 courses, 3 scoped completed paths, 27 partial courses, 303 lessons, 606 paired theory/practical exercises (10 coding exercises study-only), 2,424 progressive hints, 296 revision items, 19 mini-projects, 15 Workshop templates and 16 field guides. 917 coding cases across all courses: 903 verified across releases and 14 unverified study preview cases.

Next sequential focus: Data Structures & Algorithms, following COURSE_COMPLETION_ROADMAP.md.
