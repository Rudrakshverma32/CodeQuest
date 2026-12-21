# CodeQuest Part 21 — Test report (v0.21.0)

## Release scope
Cumulative upgrade of the exact Part 20 archive, SHA-256 `ee231dbd0b0a0527f3abdbb187d9d99d51400489def521e0fded52ce462f1981`. Part 21 focuses on Data Structures & Algorithms, expanding 28→86 lessons in ten ordered chapters. New: 58 theory/practical pairs, 197 coding cases, 65 revision items (58 new and seven old gaps), six self-assessed mastery checkpoints, route planner multi-file Workshop capstone and DSA_ADVANCED_PRACTICE.md. The full DSA course has 11 beginner, 24 intermediate, 35 advanced and 16 expert-oriented lessons; 72 Python, 11 C++ and 3 C coding labs. Python is the primary language for new algorithms, with C arrays and linked-list labs for university practice. C, C++ and Python remain complete for their explicitly declared core scopes. The remaining 26 courses are partial.

Chapter sequence: Algorithm foundations; Arrays and searching; Sorting and selection; Linked lists and linear structures; Hashing and trees; Range queries and balanced structures; Graphs and networks; Recursion and optimization; Strings and advanced patterns; Applied mastery.

## Measured verification

| Test | Result |
|---|---|
| DSA teaching examples | 86/86 passed |
| DSA output-prediction traces | 86/86 passed |
| DSA reference coding cases | 288/288 passed |
| Total isolated reference checks | 460/460 passed (313 new, 147 retained) |
| Focused regression suite | 32/32 test methods passed |
| Route planner Workshop scenarios | 4/4 passed within capstone test method |
| Route planner standalone unit tests | 4/4 passed |
| JS rendering assertions | Four release template test scripts passed |
| Prior course and exercise preservation | Passed |
| Actual Chromium browser launch | Blocked (missing executable) |

Reference verification is performed with CodeQuest's existing isolated Linux Python/C/C++ runner, not mock stdout. The initial batch exposed a systematic leading-space bug in generated Python reference source; corrected indentation, parsed all new Python code and reran the **entire** DSA suite. The final run passed 460 checks: 172 snippets and 288 practical cases, including 116 new snippets and 197 new practical cases. Logs: part21-dsa-references.log (initial failures), part21-dsa-references-final.log (final). All legacy DSA references also passed unchanged.

The 32 focused tests cover course/revision schemas, four completed path statuses, real coding submission acceptance/rejection, saved progress, HTTP/bootstrap, adventure, Workshop ZIP/version behavior, installation diagnostics, selected previous course tests and the new capstone. The capstone method checks four interactive scenarios and ZIP roundtrip; standalone tests check stale heap entries, ties, unreachable/self-routes, invalid commands, parallel edges and capacity. The independent Bellman–Ford oracle checks all 64 possible directed edge subsets on three vertices with fixed weights, for each of three source vertices; also validates route endpoints, path uniqueness and weight. This bounded exhaustive check is not an all-graph proof. Logs: part21-regression.log, part21-capstone-unit.log.

Node template rendering tests for completed and partial statuses, progress counters, chapter headings, guide routes/download controls and Workshop options all passed (part21-render.log). This is not actual browser DOM interaction or screenshot acceptance. Direct Chromium launch was attempted and failed because the wrapper could not find its executable (part21-direct-browser.log). Native Windows code execution remains intentionally disabled; WSL2 remains unverified.

## Backward compatibility
Exact Part 20 archive comparison: all 29 other course objects identical; 28 older DSA lesson objects unchanged except chapter assignment/order; all 303 legacy coding definitions and 296 legacy revision records unchanged. Stable IDs, existing APIs, runtime adapters and progress DB schema retained. Global count/status assertions updated to track cumulative additions without removing old content checks. Back up your database before upgrading.

## Limitations
The DSA path is complete **only for its declared core undergraduate and applied algorithms scope**, not every known data structure or professional/competitive-programming certification. Advanced geometry, FFT, advanced number theory, full B-tree maintenance, persistent structures, formal reductions and specialist proofs, and large-scale benchmarking require additional study. The B-tree lab is search-only; suffix array is intentionally naive; flow lab uses a bounded residual matrix. Most new DSA labs are Python rather than every algorithm in C/C++; an independent C transfer guide is included. Output checking cannot enforce a specified source technique or prove complexity. Six checkpoints and capstone rubric are self-assessed, not a full new timed exam engine. The route planner is a synthetic in-memory educational project, not live navigation. No runtime changes or new dependencies. The full historic non-DSA reference suite, direct browser acceptance, native Windows/WSL2, real Ollama inference and independent isolation/security audit remain unverified.

## Cumulative counts
30 courses: 4 complete scoped paths, 26 partial. 361 lessons, 722 paired theory/practical exercises (10 coding exercises study-only), 2,888 hints, 361 revision cards/questions, 20 mini-projects, 16 Workshop templates, 17 field guides. 1,114 coding cases (1,100 verified across releases, 14 unverified study-preview cases).

Next sequential focus: Java, following COURSE_COMPLETION_ROADMAP.md.
