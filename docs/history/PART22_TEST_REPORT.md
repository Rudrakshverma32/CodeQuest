# CodeQuest Part 22 — Test report (v0.22.0)

## Release scope
Cumulative upgrade of exact Part 21 archive, SHA-256 `63ed70a980666d954b0b74aafb8c05f410e2918eaeb228f575428a4f98b3df47`. Focus: Java 21 core language and applied standard-library engineering. Java expands from six to **66 lessons** across nine chapters: 14 beginner, 28 intermediate, 18 advanced, six expert-oriented. Added 60 theory/practical pairs, 186 practical cases, 60 revision questions, six independent self-assessed mastery checkpoints, a multi-file inventory service capstone, and JAVA_EXTERNAL_PRACTICE.md. Every Java lesson has a revision question. Previous C, C++, Python and DSA paths retain scoped-complete status; 25 other courses remain partial.

Chapter sequence: Getting started; Control flow and methods; Arrays and text; Object-oriented design; Generics and collections; Exceptions, resources and APIs; Functional and modern Java; Concurrency and engineering; Applied mastery.

## Measured verification
| Check | Result |
|---|---|
| Java teaching examples | 66/66 passed |
| Java output-prediction traces | 66/66 passed |
| Java coding reference cases | 202/202 passed |
| Total isolated Java reference checks | 334/334 passed (306 new, 28 retained) |
| Focused regression suite | 37/38 methods passed; one inherited Node runtime incompatibility |
| Java Workshop API via real localhost HTTP | 1/1 passed |
| New Java Workshop capstone scenarios | 4/4 passed, within focused regression |
| Exported Java capstone named checks | 4/4 passed |
| Java single/multi-file isolation regression | Both methods passed |
| JS template rendering | Five release test scripts passed |
| Prior content preservation | Passed |
| Direct browser launch | Blocked: Chromium executable missing |

### Java runtime and reference execution
OpenJDK Java/compiler 21.0.13.1 was installed, but the standalone javac launcher was absent. The installed jdk.compiler module is present and supports Java 21 source. The Java adapter now uses the trusted JDK's javac if available, else runs the actual jdk.compiler module through the Java launcher *inside the existing isolated worker*. No annotation processors, network/subprocess access, resource-limit or seccomp relaxation. Runtime home under /usr is required; readiness smoke-tests remain fail-closed. Root Main.java bounded multi-file Workshop projects compile all .java source files into the private workspace and execute Main, not arbitrary entry class names. Java 21 patterns, records, streams, UTF-8 file I/O and bounded same-process threads were exercised. The full reference suite passed, including all 12 prior examples/traces and 16 prior coding cases. See part22-java-references.log. No historical non-Java reference suite rerun.

### Capstone, integration and security
The new inventory service uses immutable Product records, validated commands, TreeMap, OptionalLong sale outcomes, long integer cents, immutable snapshots and explicit checks. Four capstone command scenarios test successful sales, duplicates, invalid commands, insufficient stock, sorting, restock, oversized input and large cents. Export ZIP roundtrip and correct entry restrictions checked. Standalone compilation of trusted exported files and execution of InventoryTests passed its four named methods (transitions, validation, capacity, boundaries). Initial standalone compilation explicitly passed --release 21, which this stripped modular compiler rejects; using the installed Java 21 compiler's default target compiled and passed. A normal complete JDK 21 is recommended for external build-tool work. See part22-capstone-standalone-initial.log and part22-capstone-standalone.log.

Real loopback HTTP test created Java Workshop project, executed TEST through the server and exported its ZIP. See part22-http.log. Both existing single-file and new multi-file Java restriction tests passed: private host paths inaccessible, process creation and socket access denied, bad source rejected, time limit enforced by existing single-file test. These are limited checks, not an independent isolation audit.

### Regression and environment caveats
The regression suite ran 38 tests: 37 passed, one failed in the old JavaScript Workshop execution subtest. The installed Node 24.24.0 rejects the existing --no-expose-wasm flag. Executing the same smoke test on the exact Part 21 baseline reproduced the identical failure. JavaScript adapter and sandbox flags are unchanged; do not remove safety-related settings to force compatibility. Use a compatible previously verified local Node installation pending separately tested adapter work. Other Python/C/C++ Workshop templates passed. The first smaller focused run also had an erroneous unittest class selector (four Java tests passed, one nonexistent class produced a loader error). The final broader run used the correct legacy Java test and passed it. See part22-java-focused.log and part22-regression.log. Separate Java HTTP test passed.

Five Node template-rendering checks passed, including root Main.java availability and exclusion of Helper.java as direct runnable entry. Node template tests do not prove live browser layout or user interaction. Actual Chromium launch failed because /usr/lib/chromium/chromium is missing; see part22-direct-browser.log. Native Windows code execution remains intentionally disabled; WSL2, real Ollama and full browser HTTP acceptance remain unverified.

## Backward compatibility
Compared to the exact previous archive: all 29 other course objects identical; six legacy Java lessons unchanged except chapter assignment/order; all 361 old practical definitions and 361 revision records unchanged. Existing lesson IDs, APIs and database schema preserved. Previous test assertions updated only for cumulative course status, counts and release version. Java runtime adapter and Workshop execution extension are deliberate; no independent audit. Back up progress database before upgrading.

## Limitations
Java completion is explicitly scoped to Java 21 core and applied standard library. Advanced JVM tuning, named modules and packaging, Maven/Gradle, JUnit, JDBC, networking, enterprise frameworks and production-scale concurrency require additional trusted external work. CompletableFuture lesson uses completed futures to teach composition; other bounded executor/thread examples do run actual same-process threads. The capstone is an in-memory educational baseline, not real commerce, automatic capstone grading or professional certification. Output checks cannot enforce implementation technique. Six independent checkpoints are self-assessed. Full historical test suite and external toolchains are not fully verified.

## Cumulative counts
30 courses: five scoped complete paths, 25 partial. 421 lessons, 842 paired theory/practical exercises (10 coding study previews), 3,368 hints, 421 revision questions, 21 mini-projects, 17 Workshop templates and 18 field guides. 1,300 coding cases (1,286 verified across releases; 14 unverified study-preview cases).

Next sequential focus: HTML, following COURSE_COMPLETION_ROADMAP.md.
