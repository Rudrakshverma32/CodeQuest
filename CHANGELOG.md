# CodeQuest changelog

## Current Windows and offline updates

- Added a native Windows launcher, optional trusted execution, portable runtime support and Windows smoke tests.
- Expanded revision scheduling and grading feedback. Added offline CodeMirror, project cancellation, queued runs and progress transfer with rotating SQLite backups.
- Tightened loopback header checks and Linux filesystem restrictions. Added memory diagnostics and sandbox regression tests.
- Unified the release identifier in [engine/version.py](engine/version.py) and generated the [catalog inventory](CONTENT_MANIFEST.json) from current content.

See [current limitations](KNOWN_LIMITATIONS.md) for platform requirements. Earlier counts, test environments and restrictions below describe their respective releases. Use the [README](README.md) for current startup instructions.

## Curriculum and feature history

| Part | Main change | Archived checks |
| --- | --- | --- |
| 46 | Applied AI | [Report](docs/history/PART46_TEST_REPORT.md) |
| 45 | Deep Learning | [Report](docs/history/PART45_TEST_REPORT.md) |
| 44 | Machine Learning | [Report](docs/history/PART44_TEST_REPORT.md) |
| 43 | Data Science | [Report](docs/history/PART43_TEST_REPORT.md) |
| 42 | R | [Report](docs/history/PART42_TEST_REPORT.md) |
| 41 | Dart | [Report](docs/history/PART41_TEST_REPORT.md) |
| 40 | Lua | [Report](docs/history/PART40_TEST_REPORT.md) |
| 39 | Ruby | [Report](docs/history/PART39_TEST_REPORT.md) |
| 38 | PHP | [Report](docs/history/PART38_TEST_REPORT.md) |
| 37 | Kotlin | [Report](docs/history/PART37_TEST_REPORT.md) |
| 36 | C# | [Report](docs/history/PART36_TEST_REPORT.md) |
| 35 | Rust | [Report](docs/history/PART35_TEST_REPORT.md) |
| 34 | Go | [Report](docs/history/PART34_TEST_REPORT.md) |
| 33 | Bash | [Report](docs/history/PART33_TEST_REPORT.md) |
| 32 | Software Engineering and System Design | [Report](docs/history/PART32_TEST_REPORT.md) |
| 30 | Operating Systems | [Report](docs/history/PART30_TEST_REPORT.md) |
| 29 | Backend Web Development | [Report](docs/history/PART29_TEST_REPORT.md) |
| 28 | Database Management Systems | [Report](docs/history/PART28_TEST_REPORT.md) |
| 27 | SQL | [Report](docs/history/PART27_TEST_REPORT.md) |
| 26 | TypeScript | [Report](docs/history/PART26_TEST_REPORT.md) |
| 25 | JavaScript | [Report](docs/history/PART25_TEST_REPORT.md) |
| 24 | CSS | [Report](docs/history/PART24_TEST_REPORT.md) |
| 23 | HTML | [Report](docs/history/PART23_TEST_REPORT.md) |
| 22 | Java | [Report](docs/history/PART22_TEST_REPORT.md) |
| 21 | Data structures and algorithms | [Report](docs/history/PART21_TEST_REPORT.md) |
| 20 | Python | [Report](docs/history/PART20_TEST_REPORT.md) |
| 19 | C++ | [Report](docs/history/PART19_TEST_REPORT.md) |
| 18 | C | [Report](docs/history/PART18_TEST_REPORT.md) |
| 17 | Interview preparation | [Report](docs/history/PART17_TEST_REPORT.md) |
| 16 | Advanced practice | [Report](docs/history/PART16_TEST_REPORT.md) |
| 15 | Computer science essentials | No separate report |
| 14 | Full-stack web development | [Report](docs/history/PART14_TEST_REPORT.md) |
| 13 | Deep Learning and Applied AI | [Report](docs/history/PART13_TEST_REPORT.md) |
| 12 | Advanced lessons and guided capstones | [Report](docs/history/PART12_TEST_REPORT.md) |
| 11 | Additional language courses | [Report](docs/history/PART11_TEST_REPORT.md) |
| 10 | Scientific Python and machine learning | [Report](docs/history/PART10_TEST_REPORT.md) |
| 9 | Quest Hall | [Report](docs/history/PART9_TEST_REPORT.md) |
| 8 | Pixel Mentor | [Report](docs/history/PART8_TEST_REPORT.md) |
| 7 | Multi-file Workshop | [Report](docs/history/PART7_TEST_REPORT.md) |
| 6 | Advanced lessons and learning journeys | [Report](docs/history/PART6_TEST_REPORT.md) |
| 5 | Web Studio and structured grading | [Report](docs/history/PART5_TEST_REPORT.md) |
| 4 | Algorithm visualizer | [Report](docs/history/PART4_TEST_REPORT.md) |
| 3 | Run controls and saved drafts | [Report](docs/history/PART3_TEST_REPORT.md) |
| 2 | Coding Lab and local grading | [Report](docs/history/PART2_TEST_REPORT.md) |
| 1 | Offline lessons and SQLite progress | [Report](docs/history/TEST_REPORT.md) |

The [original inventory](docs/history/original-manifest.json) retains release-specific counts and historical verification claims.

## Release notes

### CodeQuest v0.46.0 · Applied AI

Open Learn → Applied AI → Text normalization. The 13 chapters include 52 lessons. In Mastery checklist & capstone, trace a support query before solving THREADLY support assistant. See APPLIED_AI_PRACTICE.md for 24 challenges and five project briefs. The separate local-applied-ai-lab includes a command-line project and its tests.

### CodeQuest v0.45.0 · Deep Learning

Open Learn → Deep Learning → Perceptrons and weighted inputs. The 13 chapters include 52 lessons. In Mastery checklist & capstone, trace a gradient update before solving One complete training step. See DEEP_LEARNING_PRACTICE.md for 24 challenges and five project briefs. The separate local-deep-learning-lab includes a command-line project and its tests.

### CodeQuest v0.44.0 · Machine Learning

Open Learn → Machine Learning → Supervised learning and train/test splits. The 13 chapters include 52 lessons. In Mastery checklist & capstone, trace a validation and test batch before solving THREADLY review policy. See MACHINE_LEARNING_PRACTICE.md for 24 challenges and five project briefs. The separate local-machine-learning-lab includes a command-line project and its tests.

### CodeQuest v0.43.0 · Data Science

Open Learn → Data Science → Mean, median and spread. The 13 chapters include 52 lessons. In Mastery checklist & capstone, trace a batch of orders before solving THREADLY returns audit. See DATA_SCIENCE_PRACTICE.md for 24 challenges and five project briefs. The separate local-data-science-lab includes a command-line project and its tests.

### CodeQuest v0.42.0 · R

The two former R preview exercises now read input. Update any saved hardcoded answers. Back up your previous data folder and close CodeQuest. Extract into a fresh directory and copy your backed-up data folder into CodeQuest before launching. Keep the original until you verify your progress.

Open Learn → R → Vectors and assignment. The 13 chapters include 52 lessons. In Mastery checklist & capstone, trace a batch of readings before solving Sensor audit. See R_PRACTICE.md for 24 challenges and five project briefs. The separate local-r-lab includes a command-line project and its tests.

### CodeQuest v0.41.0 · Dart

Open Learn → Dart → Variables and output. The 13 chapters include 52 lessons. In Mastery checklist & capstone, trace a kiosk transaction before solving Ticket kiosk. See DART_PRACTICE.md for 24 challenges and five project briefs. The separate local-dart-lab includes a command-line project and its tests.

### CodeQuest v0.40.0 · Lua

Open Learn → Lua → Local variables. The 13 chapters include 52 lessons. In Mastery checklist & capstone, trace a rover route before solving Solar rover. See LUA_PRACTICE.md for 24 challenges and five project briefs. The separate local-lua-lab includes a command-line project and its tests.

### CodeQuest v0.39.0 · Ruby

Open Learn → Ruby → Variables and puts. The 13 chapters include 52 lessons. In Mastery checklist & capstone, trace a borrowing queue before solving Two-copy lending desk. See RUBY_PRACTICE.md for 24 challenges and five project briefs. The separate local-ruby-lab includes a command-line project and its tests.

### CodeQuest v0.38.0 · PHP

Open Learn → PHP → Variables and arithmetic. The 13 chapters include 52 lessons. In Mastery checklist & capstone, trace a THREADLY return batch before solving THREADLY returns audit. See PHP_PRACTICE.md for 24 challenges and five project briefs. The separate local-php-lab includes a tested local web form.

### CodeQuest v0.37.0 · Kotlin

Open Learn → Kotlin → val, var and functions. The 13 chapters include 52 lessons. In Mastery checklist & capstone, trace a transit card batch before solving Transit card audit. See KOTLIN_PRACTICE.md for 24 challenges and five project briefs. The separate local-kotlin-lab includes a tested command-line implementation.

### CodeQuest v0.36.0 · C#

Open Learn → C# → C# program structure. The 13 chapters include 52 lessons. In Mastery checklist & capstone, trace a garage batch before solving Garage audit. See CSHARP_PRACTICE.md for 24 challenges and five project briefs. The separate local-csharp-lab includes a tested command-line implementation.

### CodeQuest v0.35.0 · Rust

Open Learn → Rust → Variables and mutability. The 14 chapters include 52 lessons. In Mastery checklist & capstone, trace a stockroom batch before solving Stockroom audit. See RUST_PRACTICE.md for 24 challenges and five project briefs. The separate local-rust-lab includes a tested command-line implementation.

### CodeQuest v0.34.0 · Go

Close the previous version and back up its data folder. Extract this ZIP into a fresh directory. Copy your backed-up data folder into CodeQuest before launching. Keep the old version until you verify your progress.

Open Learn → Go → Packages, variables and input. Work through 52 lessons in 13 chapters. Open Mastery checklist & capstone to step through shipment records. Try the 24 practice prompts and five project briefs in GO_PRACTICE.md. For the standalone module and tests open local-go-lab/README.md.

The catalog has 28 courses and 1,089 lessons. Sixteen core paths are complete and twelve courses remain partial. COA and Computer Networks remain excluded. See docs/history/PART34_TEST_REPORT.md for verification and limits.

### CodeQuest v0.33.0 · Bash & Shell Scripting

Start with Learn → Bash & Shell Scripting → Commands, arguments and output. The 12 chapters include 52 lessons with graded labs. Open Mastery checklist & capstone to trace a ledger, read worked examples and try the 24 independent prompts.

In My Workshop create Order ledger and select main.sh. Run with blank input for a demonstration. Implement report in practice.sh and run main.sh with CHECK. For the local terminal exercises open local-bash-lab/README.md. See BASH_PRACTICE.md and docs/history/PART33_TEST_REPORT.md.

The catalog has 28 courses and 1,039 lessons. Fifteen core paths are complete and thirteen courses remain partial. COA and Computer Networks remain excluded.

Close CodeQuest and back up your existing data folder. Extract the ZIP into a fresh directory and copy the backed-up data folder into CodeQuest before launching. Keep the old copy until you have verified your progress.

### CodeQuest v0.32.0 · Software Engineering & System Design

Start with Learn → Software Engineering & System Design → Making a promise testable. Work through 52 lessons in 12 chapters. The mastery guide includes an interactive booking race, worked examples, 24 challenges and five self-assessed briefs.

In My Workshop create The last seat. Choose main.py and run with blank input. Implement practice.py and run main.py with CHECK to verify your work. See SE_PRACTICE.md for the assignment and docs/history/PART32_TEST_REPORT.md for verification and limits.

The catalog has 28 courses with 989 lessons. Fourteen core paths are complete and fourteen courses remain partial. COA and Computer Networks remain excluded.

Close the previous release and back up its data folder. Extract the ZIP into a new folder and copy your backed-up data folder into CodeQuest before first launch. Keep your previous copy until you verify progress.

### Operating Systems

Open Mastery checklist & capstone in the Operating Systems course to run the interactive simulator. Select Quantum example and compare quantum 1 with 3. Click any CPU tick to see the job, page, frame order and fault count. OS_PRACTICE.md contains worked calculations, 27 challenges and five assessment briefs.

In Workshop choose Scheduler and memory lab. Select main.py and run with blank input for the reference. Implement practice.py and enter CHECK to verify your work. Export and extract the ZIP to use index.html independently in a browser.

The catalog contains 940 lessons with paired labs and revision questions. C, C++, Python, DSA, Java, HTML, CSS, JavaScript, TypeScript, SQL, DBMS, Backend Web Development and Operating Systems have complete core paths within their declared scopes. 15 courses remain partial.

See docs/history/PART30_TEST_REPORT.md for results and limitations.

### CodeQuest v0.29.0 — Backend Web Development (cumulative Part 29)

The course has 12 chapters and 52 labs. BACKEND_PRACTICE.md includes a worked order trace, 27 independent challenges and five assessment briefs. Choose THREADLY order API in Workshop. Run main.py with empty input to check the reference. Implement practice.py and enter CHECK to test your code.

Export the project for localhost HTTP. From the extracted folder run `python test_http.py` and `python server.py` for the reference or add `--practice` to each command for your implementation. Open http://127.0.0.1:8765/ to place fictional orders. All clients share one local identity. Use sample data only.

The catalog contains 898 lessons with paired labs and revision questions. C, C++, Python, DSA, Java, HTML, CSS, JavaScript, TypeScript, SQL, DBMS and Backend Web Development have complete core paths within their declared scopes. 18 courses remain partial. Operating Systems is next.

See docs/history/PART29_TEST_REPORT.md for verification and limits.

### CodeQuest v0.28.0 — Database Management Systems (cumulative Part 28)

Use DBMS_PRACTICE.md alongside the 12 chapters. In Workshop choose Campus registration. Edit practice.py and run main.py with CHECK as input to test your work. Empty input runs the worked solution. The Python runner uses SQLite with a shared in-memory database.

The catalog has 850 lessons with paired labs and revision questions. C, C++, Python, DSA, Java, HTML, CSS, JavaScript, TypeScript, SQL and DBMS have complete core paths within their declared scopes. 19 courses remain partial. Backend Web Development is next.

See docs/history/PART28_TEST_REPORT.md for verification and limits.

### CodeQuest v0.27.0 — SQL (cumulative Part 27)

Use SQL_PRACTICE.md alongside the 16 chapters. In Workshop choose the THREADLY sales audit. Write report.sql and run main.py with CHECK as input to grade your work. Empty input runs the worked solution. The Python runner uses built-in SQLite.

The catalog has 802 lessons with paired labs and revision questions. C, C++, Python, DSA, Java, HTML, CSS, JavaScript, TypeScript and SQL have complete core paths within their declared scopes. 20 courses remain partial. Database Management Systems (DBMS) is next.

See docs/history/PART27_TEST_REPORT.md for verification and limits.

### CodeQuest v0.26.0 — TypeScript mastery path (cumulative Part 26)

Open Learn → TypeScript → From JavaScript to TypeScript. Work through 100 lessons in 15 chapters. The mastery checklist links to 50 independent challenges, project briefs and a quick reference. Read TYPESCRIPT_PRACTICE.md offline. In Workshop choose THREADLY TypeScript inventory and run main.ts with empty input. Read model.ts and checks.ts, implement practice.ts and point the main.ts import to ./practice. Compare against ledger.ts after your own attempt.

For local TypeScript execution install Node and TypeScript 5.9.3 with node and tsc on PATH in the Linux environment running CodeQuest. See LANGUAGE_SETUP.md. Runtimes and browsers are not bundled. Back up your progress database before upgrading. Earlier lesson IDs remain unchanged.

The catalog contains 706 lessons with paired labs and revision questions. C, C++, Python, DSA, Java, HTML, CSS, JavaScript and TypeScript have complete core paths within their declared scopes. The remaining 21 courses are partial. SQL is next.

See docs/history/PART26_TEST_REPORT.md for checks and limitations.

### CodeQuest v0.25.0 — JavaScript mastery path (cumulative Part 25)

Open Learn → JavaScript → First programs. Work through 100 lessons in 15 chapters. The mastery checklist links to the challenge bank, project briefs and quick reference. Read JAVASCRIPT_PRACTICE.md offline. In Workshop create the THREADLY JavaScript cart and run main.js for the reference tests. Export and extract the ZIP. Open starter.html and edit practice.js. Compare index.html and cart.js after an independent attempt.

The catalog contains 608 lessons with paired labs and revision questions. C, C++, Python, DSA, Java, HTML, CSS and JavaScript have complete core paths within their declared scopes. The remaining 22 courses are partial. TypeScript is next.

### CodeQuest v0.24.0 — CSS mastery path (cumulative Part 24)

Open Learn → CSS. Work through 50 lessons in nine chapters. Use Preview CSS in the lab to apply a draft to sample cards at a chosen viewport width. Read CSS_PRACTICE.md for the assessment. In Workshop export THREADLY and extract the files. Open starter.html, edit practice.css and refresh. Compare your result with index.html and site.css after an independent attempt.

The catalog now contains 517 lessons with paired labs and revision questions. C, C++, Python, DSA, Java, HTML and CSS have complete core paths within their stated scopes. The remaining 23 courses are partial. JavaScript is next.

### CodeQuest v0.23.0 — HTML mastery path (cumulative Part 23)

Open Learn → HTML → Chapter 1. Work through 54 lessons in nine chapters. Use HTML_PRACTICE.md for independent assignments. Build the event site yourself before comparing it with Workshop → Campus Code Day → Export ZIP. Extract the project and open index.html. The sample is offline and accepts no bookings.

The catalog now contains 471 lessons with paired labs and revision questions. C, C++, Python, DSA, Java and HTML have complete core paths within their stated scopes. The other 24 courses remain partial. CSS is next.

### CodeQuest v0.22.0 — Java mastery path (cumulative Part 22)

421 lessons across 30 courses, 842 theory/practical exercises, 3,368 progressive hints and 421 revision items. Java expands from six to 66 lessons in nine chapters, with 202 coding cases, 66 revision questions, six self-assessed checkpoints and multi-file Java inventory service. New: root Main.java Workshop projects compile in the existing isolated runner; OpenJDK installations missing javac launcher can use their installed jdk.compiler module. Use JDK 21 for the new language/API material. External frameworks, package managers and deployment require separate practice. C, C++, Python and DSA stay complete for their declared scopes. Other 25 courses remain partial. See JAVA_EXTERNAL_PRACTICE.md, COURSE_COMPLETION_ROADMAP.md and docs/history/PART22_TEST_REPORT.md. Back up your progress database before upgrading.

### CodeQuest v0.21.0 — Data Structures & Algorithms mastery path (cumulative Part 21)

361 lessons across 30 courses, 722 theory/practical exercises, 2,888 progressive hints and 361 revision items. DSA expands from 28 to 86 lessons across ten chapters, with 288 coding cases, 86 revision items, six self-assessed mastery checkpoints and the multi-file route planner. New labs use mostly Python plus C array and linked-list exercises; earlier C++ tasks remain. C, C++ and Python retain their complete scoped core paths. 26 courses remain partial. See DSA_ADVANCED_PRACTICE.md, COURSE_COMPLETION_ROADMAP.md and docs/history/PART21_TEST_REPORT.md. Back up your progress database before upgrading.

### CodeQuest v0.20.0 — Python mastery path (cumulative Part 20)

303 lessons across 30 courses, 606 theory/practical exercises, 2,424 progressive hints and 296 revision cards/questions. Part 20 expands Python from 21 to 71 lessons in nine chapters, with 224 Python coding test cases, 71 revision items, five independent mastery checkpoints and the Python study log capstone. C17 and C++17 remain complete for their declared scopes. The remaining 27 courses are partial. Python core coverage is not an expert certification; actual concurrency, networking, third-party packages and deployment require external practice. See PYTHON_EXTERNAL_PRACTICE.md, docs/history/PART20_TEST_REPORT.md and COURSE_COMPLETION_ROADMAP.md. Back up your progress database before upgrading.

### CodeQuest v0.19.0 — C++ mastery path (cumulative Part 19)

253 lessons across 30 courses, 506 theory/practical exercises, 2,024 progressive hints and 236 revision cards/questions. Part 19 completes the scoped C++17 core and applied programming path: 58 C++ lessons in 11 chapters, 58 revision questions, 184 C++ coding cases, a mastery checklist and a multi-file task tracker capstone. The previous C17 path remains complete for its defined scope. The other 28 courses remain partial. Coverage is not learner mastery; C++20/23, specialist concurrency, embedded/GUI/platform APIs and production expertise require outside practice. Back up your progress database before upgrading. See docs/history/PART19_TEST_REPORT.md and COURSE_COMPLETION_ROADMAP.md.

### CodeQuest v0.14.0 — Full-stack web development (cumulative Part 14)

129 lessons, 22 partial courses, 258 theory/practical exercises (8 study-only), 1,032 hints, 97 flashcards and quiz questions, 10 Workshop templates. New: semantic HTML, forms, Flexbox, Grid, JSON, promises, cart state, HTTP, validation and SQLite. My Workshop → Paper & Thread storefront → Export ZIP. Review and extract the files, then run `python server.py` and open http://127.0.0.1:8770/. No extra packages, real payments or accounts. The server runs separately, not inside the learner sandbox. React/Node frameworks are conceptual guides only. See docs/history/PART14_TEST_REPORT.md.

### CodeQuest v0.13.0 — Deep Learning and Applied AI (cumulative Part 13)

### New in Part 13
118 lessons in 21 partial courses, 236 theory/practical exercises (eight study-only coding previews), 944 progressive hints, 86 revision cards and assessments, and 16 single-file mini-projects. Two new courses: Deep Learning (8 lessons) and Applied AI (4 lessons). NumPy exercises implement dense layers, scalar batch training, 2D cross-correlation and a two-layer XOR network with actual backpropagation. Ordinary Python exercises cover thresholding, sigmoid/ReLU, MSE, chain-rule gradients, single-step descent, token counting, stable softmax and lexical retrieval. See the AI/ML roadmap, Neural Nexus and AI Archive regions, and Elite Academy guides for framework concepts and language models.

Use **SCIENCE_SETUP.md** for required scientific packages and Windows/WSL setup instructions. No PyTorch or TensorFlow execution adapter has been added. The framework guide is conceptual only. All data is synthetic and embedded in the lesson samples/test inputs; retrieval is lexical ranking, not a generator. The XOR exercise trains on its four truth-table rows; it is not a generalization benchmark. No GPU execution, pretrained model weights or full transformer training is included. No changes to runner isolation or resource limits.

See docs/history/PART13_TEST_REPORT.md for test scope and limitations. The older notes below describe previous releases.

### CodeQuest v0.12.0 — Advanced courses and capstones (cumulative Part 12)

### New in Part 12
106 lessons across 19 partial courses, 106 theory exercises, 98 executable or structural coding challenges and eight study previews. 848 hints, 74 revision cards and assessments, 13 single-file mini-projects and nine Workshop templates, including three guided multi-file projects. Twelve new advanced lessons cover Python decorators, iterators, context managers; C realloc and function pointers; C++ move semantics; DSA heaps, hash tables, tries, Dijkstra and knapsack; JavaScript closures. Elite Academy contains two new Git/CLI and DOM guides.

Open My Workshop and choose Library circulation or Interactive quiz. The library runs in the Linux sandbox (select main.py and provide input from its README). Its catalog unit tests can be run by selecting test_catalog.py. The quiz is an export-only browser project: review its files, export and extract the ZIP, then open index.html locally. No in-app dynamic DOM preview or shell execution is provided. Both are working reference baselines with extension milestones and manual review rubrics, not automatically graded full capstones.

See docs/history/PART12_TEST_REPORT.md for actual verification. No new runtimes; Windows/WSL2 and direct browser HTTP acceptance remain unverified.

### New in Part 11
19 introductory courses, 94 lessons, 94 theory exercises, 86 executable or structural lab challenges plus eight study-only lab exercises, 752 progressive hints, 62 flashcards and assessments, 13 mini-projects. New isolated single-file adapters: TypeScript, Go, PHP and Ruby. Rust, C#, Kotlin and R are clearly labeled study previews with no execution adapter and unverified proposed reference code. See **LANGUAGE_SETUP.md** for prerequisites and limitations. Earlier features are retained; this is not a complete professional curriculum.

### New in Part 10
11 courses, 78 lessons, 78 practical challenges, 624 progressive hints, 222 coding cases, 12 mini-projects, 46 revision cards and quiz questions. Data Science (8 lessons) and Machine Learning (5 lessons) include original CSV projects, NumPy, pandas, Matplotlib, statistics, supervised learning, regression, KNN and evaluation. See **SCIENCE_SETUP.md** for optional scientific dependencies and diagnostics. The ordinary Python runner is unchanged for standard exercises. Plot rendering is smoke-tested, but the judge returns text only. All new content is verified; the complete old curriculum was not rerun this release.

Original, personal offline programming academy. Part 6 added six advanced lessons and coding challenges, one checkpoint project, four original field guides, five learning journeys, six revision cards and Windows/WSL setup diagnostics. It is not the complete master specification. See WINDOWS_SETUP.md for the new launcher and diagnostic steps.

### New in Part 7
Open **My Workshop** to create a project from seven original templates, including a guided two-module expense summary. Add files or nested paths, rename/move files, delete with confirmation, edit code, save or restore up to ten manual snapshots, duplicate projects, import text ZIPs and export your own ZIP. Project name and code changes auto-save after a short pause; use Save project before closing. All projects and snapshots are in the same SQLite database as learning progress. ZIP exports contain current files, not version history.

Run Python, C, C++ and JavaScript multi-file projects using the existing isolated Linux runner. Select the entry file and provide standard input if needed. C/C++ compile all matching source files; no custom build flags, external packages or executable imports. Runtime output files are temporary. HTML/CSS templates are editable and exportable; Web Studio is a separate static preview. Java and SQL are still supported in the single-file lab, not as Workshop execution targets. The new lightweight editor offers basic lexical highlighting, line numbers, Tab and auto-indent; it is not a full IDE or language server.

Limits: 100 projects; 32 files, 24 KB per file, 96 KB total source per project, ten manual snapshots per project. Import only supported UTF-8 text files; nested folders are represented by file paths, not empty directories. Source paths are validated and ZIP files are never extracted onto the host. Workshop runs are bounded but currently lack a manual Stop button. Native Windows and WSL2 compatibility are still unverified; consult WINDOWS_SETUP.md.

## Earlier features

### New in Part 6
- 65 lessons and 65 practical challenges, 183 test cases, 520 total progressive hints, 10 single-file projects, 33 flashcards and quiz questions.
- Elite Academy: six original advanced challenges, four downloadable field guides, search/course/completion filters and one checkpoint project.
- Five learning journeys track both theory and coding mastery; future topics are explicitly marked planned.
- Settings connection check, `tools/diagnose.py` (temporary database), native Windows diagnostics and WSL launcher. Actual Windows/WSL acceptance remains pending.
- Read `WINDOWS_SETUP.md` before trying code execution on Windows.

### Retained from Part 5
- Nine courses, 59 lessons, 59 coding or structural challenges, 164 reference cases, 472 total progressive hints, nine small projects, 27 flashcards and quiz questions.
- Java (4 lessons) uses a locally installed JDK and requires the entry class Main. Node.js (4 lessons) uses an installed Node runtime, discovered on PATH. Java and Node require thread support inside the Linux isolation mechanism. Readiness smoke-tests each adapter and disables failed runtimes. Tested with Java 21 and Node 22; other installations are not guaranteed.
- SQL (3 lessons): real SQLite queries on a fresh four-row students table. A single read-only SELECT; no writes, external databases, extensions or arbitrary SQL scripts. Fixed-data exercises have one test case. Custom stdin is ignored for SQL and markup tasks.
- HTML (2 lessons) and CSS (2 lessons): structural report exercises, not full HTML/CSS validators or browser-based auto-graders. CSS supports basic flat declarations; HTML reports opening tags and text rather than validating nesting. The separate Web Studio renders an actual sandboxed static preview with separate HTML and CSS editors, local browser draft, reset and safe static HTML export. Scripts, forms, links, remote assets and unsupported tags are omitted; CSS URLs, @ rules, backslashes and angle brackets are rejected. Web Studio itself also works on native Windows after launching the application.
- New local browser drafts use browser storage, not the SQLite backup.
- The original runner now allows same-process threads for Java and Node (no subprocesses); this extends the sandbox attack surface and is not independently audited. Do not run hostile third-party code. No network fallback exists.

### Retained from Part 4
- Python recursion, backtracking and file handling; C heap allocation and file I/O; C++ virtual dispatch and RAII; DSA BST, BFS, DFS, merge sort and dynamic programming.
- 44 lessons, 44 coding challenges, 135 coding cases, 352 total hints, six single-file mini-projects.
- Algorithm visualizer: binary search, bubble sort, insertion sort and BFS (fixed graph). Step backward/forward, play/pause, speed, restart, custom arrays and binary-search target.
- Revision & quizzes: 12 original flashcards and corresponding questions, course filtering, mastery toggle, scoring and feedback. Mastery is saved in the browser; assessment answers last only until reload.
- File-handling exercises operate in temporary isolated storage, not the learner’s host filesystem. Output tests do not enforce a particular implementation technique.

### Added in Part 3
- Python: functions, lists, dictionaries, exceptions, classes, expense report.
- C: arrays, functions, pointers, strings, student records.
- C++: vectors, encapsulation, templates, maps, inventory summary.
- DSA: operation counting, linear/binary search, stacks, queues, linked lists, insertion sort.
- 32 lessons, 32 coding challenges, 99 coding test cases and 256 total progressive hints. Chapter grouping, level labels, learning objectives, project briefs and project completion status.
- All material is original; this is not a full advanced curriculum. Four projects are single-file terminal exercises, not a multi-file IDE. Output checking cannot enforce a particular algorithm or class design.

### Features retained from Part 2
- Coding lab linked from every original lesson and navigation.
- Nine original coding problems across Python, C and C++; 28 verified test cases.
- Four hints and explained reference solution per problem; sample and additional cases.
- Offline CodeMirror 6 editor with line numbers, syntax highlighting, auto-indent and bracket matching. Ctrl+F searches, Ctrl+Enter runs or previews, and Tab moves focus.
- Coding Lab and Workshop share one queue. Open another exercise or project to queue a run. Stop cancels the run for the current exercise or project.
- In Settings, Export progress downloads saved SQLite data and the current Web Studio draft as one JSON file. Save lab edits first. Import progress replaces those records after confirmation. Close other tabs and let runs finish before importing. The restore limit is 256 MiB.
- Starting the server with an existing database or restoring a profile saves a timestamped SQLite copy under `data/backups/`. The five newest copies are kept. These copies exclude browser storage. Use JSON export to include the Web Studio draft.
- Real local compilation and interpretation; per-case validation and distinct coding XP, no duplicate completion rewards.
- Isolated runner uses Linux user/mount/PID/network namespaces, private size-limited tmpfs, read-only runtime mounts, chroot, dropped capabilities, seccomp and resource limits. A smoke test gates runtime availability. This is a personal-learning sandbox, not independently audited or production-grade. Do not run untrusted third-party code or expose the server to other users.

### Part 8 — Pixel Mentor (v0.8)

Open **Pixel Mentor** in the sidebar. Five modes are available: explain concepts, debug errors, review code, give a conceptual hint, and recommend practice. The 30-entry original knowledge base and 14 diagnostic patterns work without AI or internet access. In Coding Lab or My Workshop, select **Ask Pixel Mentor** to bring the current source and console into the form. You choose whether to submit it. Only the selected Workshop file is transferred. The mentor never runs your code, and it does not automatically fix it. Practice links use course context, topic keywords and previous incomplete attempts. The hint mode gives the first curated coding hint; further hints and solutions are available in Coding Lab with the normal progress tracking. Mentor hints do not increment the Coding Lab counter. Mentor conversations are not stored by CodeQuest.

### Optional Ollama integration

Ollama is not required. If you have a compatible, locally installed Ollama daemon and a previously downloaded model, start that daemon on `127.0.0.1:11434` on the same OS/environment as the Python server. If CodeQuest runs in WSL2, the daemon must be reachable at that loopback address from WSL2. Configure Ollama for offline operation with cloud features disabled. Do not use cloud models or paste secrets. In Pixel Mentor click **Detect local models**, choose a model, and check consent before asking. The default remains offline knowledge. Detection and generation use only the fixed loopback endpoint; no proxy or redirects. CodeQuest does not install Ollama or download models. Generation is bounded to a 2,048-token context and up to 350 predicted tokens; the request uses `keep_alive=0` to release the model afterwards. Long source/console inputs are truncated for model prompts. Actual resource usage depends on the model; start with a small model or leave this feature disabled on an 8 GB machine. Model output is displayed separately and is unverified. If the daemon is unavailable or returns an error, the curated guidance still appears. CodeQuest does not control the daemon's logging or external connectivity. Actual Ollama inference was not tested in this environment.

Run `python -m unittest discover -s tests -p test_mentor.py -v` for the new mentor tests. Optional Playwright acceptance: `python tests/part8_browser_test.py` (direct browser networking); use `--component` only for the separately labelled HTTP relay test. See `docs/history/PART8_TEST_REPORT.md` for actual results.

### Part 9 — Quest hall (v0.9)
Open **Quest hall** from the sidebar or dashboard. Change your daily target (1–10), see the Monday-based weekly goal, view a 14-day activity calendar, explore nine course regions and their chapter mastery, take existing boss challenges and equip earned pixel-avatar skins. First-time successful theory and coding completions each earn the existing 25 XP; repeat submissions, hints, and Run Code do not add activity credit. Existing saved progress retains lifetime XP and achievements. Dates are recorded only from v0.9 onward using the server's local calendar, so old streaks are not reconstructed. No lesson requires XP or an avatar. Data is stored in the same SQLite database. See `docs/history/PART9_TEST_REPORT.md` for measured testing.

### Part 15 — Computer science essentials (v0.15)
The Systems lab includes FCFS scheduling and FIFO page replacement with Python source and tests.

### Part 16 — Advanced practice (v0.16)
13 new lessons: advanced collections, CSV, bit masks, lower_bound, HashMap, reduce, HAVING, prefix sums, union-find, Bash basics and Lua/Dart study previews. CSV Report Generator is a new Workshop template. Bash requires /usr/bin/bash on Linux; use shell built-ins only. See docs/history/PART16_TEST_REPORT.md.

## Historical limitations by release

These archived notes describe past builds.

### Part 46 Applied AI

The course uses isolated Python for 51 exercises and the scientific runtime for the NumPy image exercise. The assistant retrieves approved articles using lexical rules. It can misunderstand negation and ambiguous language. It does not call a hosted model, inspect accounts or perform actions. The local lab compares two retrieval methods on fictional examples. Windows and WSL2 were not tested. Independent briefs require self-review.

### Part 45 Deep Learning

The grader uses ordinary Python for 49 exercises and the scientific Python runtime for three. The browser simulator traces a single ReLU training step in JavaScript. The separate local lab trains a NumPy model on synthetic images. GPU training, deployment and framework projects are outside this course. Windows and WSL2 were not tested. Independent briefs require self-review.

### Part 44 Machine Learning

The lesson grader uses standard Python for 47 exercises and the scientific Python runtime for five. The browser simulator evaluates supplied scores with JavaScript. The separate local lab trains a scikit-learn model on synthetic orders. Results do not establish real-world performance. Deep learning follows separately. Windows and WSL2 were not tested. Independent briefs require self-review.

### Part 43 Data Science

The course covers applied data analysis. Predictive modeling follows in Machine Learning. The scientific packages are separate prerequisites for 21 exercises. Charts are graded through program output and figure properties. The browser audit is a JavaScript demonstration. The local CSV project uses standard Python. Windows and WSL2 were not tested. Independent briefs require self-review.

### Part 42 R

The isolated R grader runs single-file scripts with the base package only. The stats and utils packages require startup operations blocked by the sandbox on the tested system. Graphics, extra packages and multi-file Workshop execution are outside this course. The JavaScript simulator demonstrates the audit rules. The local R lab runs separately. Windows and WSL2 were not tested. Independent project briefs require self-review.

### Part 41 Dart

The Dart grader runs single-file Dart SDK 3.14.4 scripts. The browser simulator illustrates ASCII commands in JavaScript. The multi-file Dart lab runs separately. Flutter, package management and mobile deployment are outside this course. Windows and WSL2 were not tested. Independent project briefs require self-review.

### Part 40 Lua

The Lua grader runs single-file Lua 5.4 scripts. The browser simulator illustrates ASCII commands in JavaScript. The multi-file Lua lab runs separately. Game engines, native extensions and C embedding are outside this course. Windows and WSL2 were not tested. Independent project briefs require self-review.

### Part 39 Ruby

The Ruby grader uses single-file command-line programs with external gems disabled. The lending simulator illustrates the rules in JavaScript. The local Ruby project runs separately. Rails, production applications, third-party gems and multi-file Ruby Workshop execution are outside this course. Windows and WSL2 were not tested. Independent project briefs require self-review.

### Part 38 PHP

Coding exercises use PHP CLI with -n, without extensions enabled by php.ini. HTTP exercises in CodeQuest model request data as text. The separate local PHP lab runs a real form with sample data on loopback. It does not issue payments or store orders. Composer, frameworks, database integration, production hosting and multi-file PHP Workshop support are outside this path. Windows and WSL2 were not tested. Independent projects and code style require self-review.

### Part 37 Kotlin

Kotlin labs target single-file JVM console programs with top-level fun main() and no package declaration. The compiler, JDK and standard library are installed separately. Compilation repeats for each grading case and can take time. Windows and WSL2 were not tested. Android applications, Compose, Gradle, external libraries and a multi-file Kotlin Workshop are outside this course. The interactive transit trace uses JavaScript. Grading compares output. Code quality and independent projects need self-review.

### Part 36 C#

C# grading supports single-file console programs using Mono and mcs with C# 7.2. The toolchain is installed separately. Windows, WSL2 and other Mono builds were not tested. Modern .NET SDK projects, NuGet, graphical applications and multi-file C# Workshop projects are outside this release. The garage trace is a JavaScript teaching aid. Grading compares output. Code style, implementation choices and independent project briefs are self-assessed.

### Part 35 Rust

This release verifies single-file Rust 2021 programs using the standard library on Linux. Install the toolchain separately. Native Windows execution, WSL2, other Rust installations and non-x86 platforms were not tested. Cargo dependencies, async runtimes, unsafe Rust and multi-file Rust Workshop support are outside this release. The interactive trace is a JavaScript teaching aid. Grading uses rustc and checks output. Implementation choices and independent briefs need self-review.

### Part 34 Go

The Go lessons use standard packages. The shipment simulator demonstrates classification in JavaScript. It does not compile Go. The separate local module uses your Go installation. This release was tested with a standalone compiler. The isolated Go grader, Windows and WSL2 were not verified. The course covers core Go. Production deployment, advanced profiling and external dependencies are outside this scope. Independent prompts and project briefs are self-assessed.

### Part 30 Operating Systems

The live simulator uses one CPU, equal-cost service ticks, shared page labels, no dispatch cost and no delay on page faults. Separate labs model switching overhead and other policies. Use these deterministic examples to study algorithm behavior. Real kernels, device timing, production workloads and multi-core execution need additional experiments.

### Part 29 backend scope

The order service is a local Python and SQLite teaching project with a single shared customer. It has no login, TLS, payments or account isolation. Use fictional data on loopback only. The access control, queue, timeout, migration and rollout exercises use simplified models. Workshop checks application logic offline. Export to run the HTTP server and integration tests. Production deployment, multi-user authentication and distributed operation require further work.

### Part 28 DBMS scope

The lessons use Python models and SQLite. Some cost formulas, concurrency schedules and replication exercises isolate a single rule. They do not implement a full distributed engine. The project simulates competing writers with two connections in one process. Test true crashes, production concurrency and server configuration separately. Grading compares output. Design proofs and project extensions require manual review.

### Part 27 SQL scope

The lab accepts a restricted set of SQLite functions. Query exercises compare output and inventory edits compare final rows. Several techniques can produce the same result. Views, indexes, triggers and schema changes belong in the separate Workshop project. Larger data, concurrency, server administration and other database dialects require further practice. The 100 lessons cover the declared SQL core. Learner proficiency requires independent work.

Earlier limitations follow by release. Current totals are in CONTENT_MANIFEST.json.

### Known limitations — v0.7.0
- This is a cumulative incremental release, not the finished platform. 65 lessons, 65 coding/structural challenges and ten single-file mini-projects are included. Full beginner-to-professional curricula, further additional languages, large capstone projects, full Elite Academy curriculum, more algorithm visualizations, comprehensive chapter quizzes, spaced repetition and offline mentor remain outstanding. Four algorithm visualizers and 33 flashcards/quiz questions now exist. BFS uses a fixed graph. Revision mastery is browser-local; quiz results are session-only and are not included in SQLite backup. The output-based judge cannot verify that a learner used a specified algorithm or class design.
- Native Windows code execution is deliberately disabled. WSL2 compatibility is not tested and depends on Linux kernel namespace support and local security policy. Do not weaken security settings to force compatibility. Linux runner supports Debian-style installed binaries. Some environments disallow namespaces; execution fails closed.
- The sandbox has passed limited security regression checks, not a professional security audit. Read-only system runtime directories are accessible to submitted code; do not store sensitive material there. The compiler and kernel are trusted. There is no dedicated VM/cgroup isolation, no security guarantee, and no support for running hostile code or public multi-user hosting. One active coding-lab job and one active Workshop run are allowed. Runtime subprocess creation and networking are blocked; Java and Node permit same-process threads with a restricted clone policy. The threaded runtime has a 2 GiB virtual address-space ceiling, not a physical RAM guarantee. No external package projects or independent audit. Memory limits exist but memory-specific error classification is not implemented.
- The local CodeMirror editor has no semantic autocomplete or automatic formatting. Lab code is saved explicitly or on Run/Submit. Workshop code auto-saves after a short pause, with explicit saving and manual versions. Unsaved changes may be lost if the browser or server closes before a successful save. Custom input is not persisted to disk. Hidden cases are hidden from the UI, not encrypted local source files.
- Full browser HTTP end-to-end and real browser persistent-storage tests remain unverified; component tests exercised the UI with real backend bridge and HTTP was tested separately. Windows and WSL2 launch are unverified. Full OS-level offline audit is not done.
- User data backups are manual; no certificate, paid service, cloud account or subscription. Local XP is educational only.

- Java and Node are tested in this Linux environment only, require compatible installed runtimes, and may fail in other JDK/Node installations. The runtime probe fails closed. The restricted Java config copy assumes a normal trusted system JDK under the mounted runtime directories.
- HTML and CSS checks compare simple structural reports, not DOM correctness or rendered style. Web Studio is a separate static preview with a limited HTML/CSS subset, no JavaScript/remote resources, and browser-local drafts. No full web development IDE or client-side scripting yet.

- Part 6 adds WSL launcher and native-Windows diagnostics but does not certify either platform. The new browser test uses a real HTTP relay in component mode; a direct Chromium connection still fails with ERR_BLOCKED_BY_ADMINISTRATOR. Real browser acceptance and persistence remain unverified. Roadmaps cover available prerequisites only, not complete career tracks. Elite Academy guides and challenges are original, not copied paid material.

- Workshop supports bounded multi-file execution for Python, C, C++ and JavaScript on compatible Linux. C/C++ compile all matching files. No manual cancellation of Workshop runs, build-system/package-manager integration, persistent runtime files, arbitrary binary files, or multi-file Java/SQL execution. Folder hierarchy is represented by nested paths; no empty-folder objects. ZIP imports are limited text archives and export contains the current files only. Snapshots remain in SQLite. The existing sandbox still has no independent audit.

### Part 8
The knowledge mentor is deterministic, not a general-purpose AI. Retrieval is keyword-based; review uses Python AST and limited heuristic rules for other languages. It is not a compiler, correctness verifier or comprehensive static analyzer. Context transfer uses only the currently selected Workshop file and visible console text. No persistent conversations, fresh exercise generation, semantic autocomplete, or automatic code repair. Local Ollama API behavior is covered by mocks; actual inference, memory usage, Windows/WSL2 connectivity and cloud-disabled daemon configuration are not verified. The app cannot independently guarantee how the separately configured Ollama daemon handles requests. Direct Chromium localhost remains blocked. The Part 8 wider regression run was interrupted by the tool timeout after 21 successful checks; seven additional distinct checks passed independently. Full reference and isolated-case suites from Part 7 were not repeated in Part 8. No new exercise content or runtime changes in this release.

### Part 9
Activity tracks first-time successful completions only, not time spent, repeated practice or login activity. Dates before v0.9 are unknown; older solved flags contribute to lifetime XP and mastery only. The streak uses the server's local calendar and is not tamper-resistant against manual clock/database changes. Quests use fixed daily/weekly criteria; bosses reuse existing challenges rather than adding new exercises. Chapter mastery means all currently available exercises, not complete professional competence. Avatar customization consists of four preset palettes; no extra XP rewards, seasonal events, or procedural levels. The broader regression run timed out after 26 passing tests (including the six new ones); six further distinct tests passed separately. Full isolated/reference suite was not repeated; direct Chromium HTTP remains blocked, and Windows/WSL2 and real Ollama remain unverified.

### Part 10
Scientific Python requires locally installed compatible packages, same-process thread support, and passing isolation smoke tests. Small serial CPU workloads only; no deep learning or GPU. Plot images are not exported from sandbox. Scientific Workshop execution not supported. Test environment used temporary test copy of Matplotlib with notebook-specific instrumentation removed; standard Windows/WSL setup not exercised. Full cumulative regression not rerun.


### Part 11
- Rust, C#, Kotlin and R are study-only; proposed code is not runtime-verified.
- Go, PHP and Ruby support single-file labs only with appropriate local tools. No external packages; Go has slower cold compilation and separate compile-only limits.
- Native Windows, WSL2, actual Ollama inference, direct browser HTTP acceptance and independent isolation audit are still outstanding.
- All curricula are introductory or partial, not full professional mastery courses.


### Part 12
Capstones are working reference baselines, with guided extensions and manual rubrics; no full capstone automatic grader. Library data is in memory per run. Browser quiz must be exported and opened after reviewing trusted source; no live DOM preview in CodeQuest. Git/CLI guide requires a local terminal and Git. Rust, C#, Kotlin and R remain study previews. No runtime adapter or Windows isolation changes in this release. Earlier curriculum reference suites have not been fully rerun. Output checks cannot enforce a particular algorithm or coding technique, only behavior on supplied cases.


### Part 13
The curriculum is partial. Framework guide is conceptual, not a verified PyTorch/TensorFlow runtime. CPU NumPy toy networks only; no GPU support, full LLM or generative RAG. Scientific packages require setup, and the browser console is text-only. Direct browser HTTP and Windows/WSL2 remain unverified. The current test environment required a temporary clean Matplotlib copy because its installed package has notebook instrumentation. No test-only dependency copies are distributed.


### Part 14 — Full-stack web development
HTML/CSS structural grading cannot guarantee correct nesting, attributes or visual appearance. React/Express are study guides only. The storefront is a trusted local demo, not production commerce, with no accounts/payments; it must be exported and launched separately. Full historical rerun, direct browser HTTP, Windows and WSL2 remain unverified.


### Part 15
These courses cover introductory and selected intermediate CSE concepts, not a complete university syllabus. OS, network and CPU exercises are simulations, not kernel, socket or hardware emulation. Systems Lab is a guided project, not an automatically graded capstone. No changes to isolated runtime security; native Windows execution remains disabled and WSL2 unverified. The initial reference batch was interrupted, with two input fixtures corrected and remaining cases verified in later batches. Complete historical regression and independent security audit remain pending. Direct Chromium localhost access is blocked by environment policy.


### Part 16 additions
Bash sandbox permits built-in commands, not general-purpose shell scripting with subprocesses. Lua/Dart examples and exercises are study previews and not runtime-verified. Rust/C#/Kotlin/R remain disabled. No full historical reference rerun or actual Windows/WSL2 verification in this release.

### Part 17
The interview pack is self-paced with a suggested timing and self-review rubric, not an automatically timed contest or chapter exam. The existing assessment is course-filtered; no distinct chapter-exam engine or new project was added. Advanced algorithms are taught through selected lessons, not a comprehensive professional curriculum. All six study-only languages remain disabled. Complete historical regression, Windows/WSL2, independent audit and actual local AI inference remain unverified.

### Part 18
The C course is complete only for its declared C17 core + applied programming scope. Specialist OS APIs, embedded work, real concurrent programs, advanced numerical computing and professional expertise require outside practice. Atomic operations in the lab are single-threaded. Mastery checkpoints and the capstone rubric are self-assessed, not a timed exam engine or professional certification; output judging does not enforce source technique. Other 29 courses remain partial. Actual browser launch failed in the Part 18 environment (missing Chromium executable); template-only rendering and Python HTTP checks passed. No runtime or database schema changes. Windows/WSL2 and independent security audit remain unverified.

### Part 19
C++17 core and applied path is complete for its explicitly declared scope, not a professional certification. C++20/23 language/library, real concurrent execution, advanced ABI, GUI, embedded and platform APIs require external practice. Atomic lab runs on one thread. Capstone is in-memory; tests assess behavior, not required technique. Mastery checklist is self-paced/self-assessed. 28 other courses remain partial. No new runtime or schema. Full historical non-C++ suite not repeated; Windows/WSL2, actual Ollama and independent security review remain unverified. Browser executable still missing locally; template rendering and focused HTTP checks passed.

### Part 20
Python is complete only for the declared Python 3 core and applied standard-library scope. Actual asyncio event loops fail inside the sandbox (socketpair denied), and real threading, multiprocessing, network access, third-party packages, production deployment and specialist experience require trusted external practice. Standard-library tasks are deterministic and bounded. The study log is an in-memory reference project with JSON serialization and validation, not a deployed product or an automatically graded capstone. Checkpoints are self-assessed. 27 other courses remain partial. No runner or database schema changes. The local Chromium executable is unavailable; template rendering and focused HTTP/regression tests passed, not direct browser acceptance. Native Windows execution remains disabled; WSL2, actual Ollama inference, complete older reference rerun and independent isolation audit remain unverified.

### Part 21
DSA core undergraduate and applied algorithm design is complete for declared scope; specialist geometry, advanced number theory, FFT, full B-tree maintenance, red-black proofs, persistent structures and large-scale performance require further practice. New labs mostly use Python plus three C-based pointer/array labs; the older C++ tasks remain. B-tree lesson covers search only, suffix array construction uses naive sorting and the max-flow lab uses a bounded residual matrix. Output grading does not enforce source technique or asymptotic complexity. Checkpoints are self-assessed, not certification. Route planner is synthetic local reference baseline, not real navigation. No runner/schema changes. Browser launch missing executable, native Windows execution disabled, WSL2 and independent isolation audit not verified. Complete previous non-DSA reference suites not rerun. Other 26 courses partial.

### Part 22
Java is scoped to Java 21 core language and applied standard library. Modules, build tools, JUnit, JDBC/service frameworks, external network access, advanced performance and production concurrency require extra trusted practice. Workshop Java projects must use root Main.java and no external dependencies. Compiler module fallback and multi-file execution retain existing restrictions, compile annotation processing is disabled, run-stage process/network blocking remains; security checks are limited, not independent audit. Concurrency examples use bounded same-process threads; CompletableFuture lesson demonstrates completed pipelines, not external async I/O. Capstone is educational in-memory reference and self-assessed; output grading cannot guarantee technique or professional expertise. 25 other courses partial. Direct browser and Windows/WSL2 remain unverified. No destructive database migration.

Part 22 additionally identified an inherited Node 24.24.0 compatibility issue: the pre-existing JavaScript adapter uses --no-expose-wasm, which the installed executable rejects. Confirmed identical failure on the exact Part 21 baseline. Java and the other tested Workshop templates passed. The JavaScript flag has not been removed or relaxed; use a compatible previously validated local Node setup pending a separately tested adapter update. This is not a Java course failure.


### Part 23

The HTML judge checks a specified source pattern. It normalizes whitespace and character references and requires explicit closing tags for non-void elements. Equivalent alternative markup can fail and browser-invalid markup may pass. It does not check rendered appearance, external files, media playback, scripts, real form submission or assistive technology. Media paths in exercises are illustrative. The project rubric requires independent review.


### Part 24

The CSS checker compares selector paths, property names and complete source reports for the taught subset. It preserves declaration order and some internal spacing. Equivalent alternatives may fail. It does not validate arbitrary CSS or calculate layout, the cascade or accessibility. The CSS lab preview uses a sandboxed sample document and excludes imports, URLs, markup and backslashes. The separate Web Studio retains its earlier restrictions. Browser behavior and the independent project rubric require manual review.


### Part 25

Node runs graded JavaScript. The browser chapter uses data transformations, mock status codes and event records for terminal practice. Real DOM, storage, focus, layout and network behavior require independent browser testing. Output grading cannot prove a requested algorithm or complexity was used. The 50 extra challenges and 16 project assignments are self-assessed. THREADLY has a starter and worked solution. Frameworks, deployment and live service integration remain outside this core path.


### Part 26

TypeScript labs use strict ES2020 and CommonJS with limited console and require declarations. Workshop accepts root main.ts and its local imports. Output tests cannot prove algorithm choice, absence of casts or type safety at external boundaries. The challenges and project briefs are self-assessed. The inventory capstone includes starter and reference code. Frameworks, deployment and specialist compiler internals need further study. Browser checks ran on Linux with Chromium. Native Windows and WSL2 remain unverified.
