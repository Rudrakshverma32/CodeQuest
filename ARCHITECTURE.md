# CodeQuest architecture
- `app.py`: standard-library HTTP server, localhost-only binding, explicit asset allowlist, JSON API, input validation, origin/host checks, CSP, SQLite persistence.
- `content/courses.json`: stable course/lesson IDs and structured educational material. `public_courses` omits answer/solution until requested; this is local practice, not DRM.
- `static/` contains the HTML shell, CSS, JavaScript modules, local JSON data and vendored CodeMirror bundle. No CDN is required.
- `tests/`: core HTTP/store/content tests, actual reference code validation, Chromium workflows (full and standalone component modes).
- `data/`: created on first launch; SQLite progress keyed by lesson ID. Preserve IDs in future releases, add migrations for schema changes.

## API
GET `/api/bootstrap` -> courses, progress, revealed solutions. GET `/api/health` -> status/version. POST `/api/action` -> lesson, action, optional value. Actions: submit, hint, solution, draft, notes, bookmark. The server verifies answers; clients never supply the correct flag. XP is derived from unique solved records. Future endpoints should be additive.

## Technical decision
The Python standard library serves the application. The browser loads the vendored assets directly. The server and [inventory generator](tools/build_manifest.py) import `VERSION` from [engine/version.py](engine/version.py). The health endpoint and bootstrap response share this value. The UI reads the bootstrap value and computes the course count from the catalog.

## Part 2 extension
`engine/jobs.py` owns challenge metadata, SQLite coding progress and one active job; `engine/runner.py` launches an isolated Linux namespace worker; `engine/sandbox.py` builds a private chroot with limited tmpfs and read-only runtime mounts, applies resource and syscall restrictions, and performs actual compilation/execution. Each test case is a fresh namespace. `/api/code/*` provides start/poll/stop/action endpoints; `/api/runtime` probes capability. On Windows the launcher defaults to study mode. Trusted mode uses desktop approval and Windows Job Objects for resource control. Native programs can access files and the network. `content/coding.json` stores original challenges, cases, hints and explanations. `static/app.js` adds lab routes and a separate coding XP count. The old output-prediction workflow is retained unchanged.

## Part 3 content expansion
Lessons may include `chapter`, `level`, `language`, `objectives`, and a `project` object (goal, milestones, extensions). Existing IDs remain unchanged. DSA is a course, not a runtime; its lessons and coding challenges specify Python or C++. The project library is derived from lesson metadata and uses the same persisted coding completion state. No database migration required. `tests/test_curriculum.py` validates trusted course data and reference code separately from the isolated learner runner.

## Part 4 extension
`content/revision.json` provides one revision card and assessment question per lesson. The browser migrates legacy mastery flags to SQLite. `engine/revision.py` schedules subsequent reviews. Quiz answers stay in the browser session. The algorithm visualizer renders local traces.

## Part 5 extensions
- Stable course IDs and SQLite schema retained. `engine/runner.py` discovers Java and Node and smoke-tests each adapter. `engine/sandbox.py` adds restricted same-process thread creation for these two runtimes; clone3 is rejected with ENOSYS to allow the safe pthread fallback, and clone without CLONE_THREAD is denied. Subprocess and networking restrictions remain active during learner runtime. Java compiles with annotation processing disabled.
- `engine/structured.py` runs inside the isolated worker: SQL uses a fresh in-memory SQLite database with an authorizer and query budget; HTML and CSS generate structural reports using a limited parser. No arbitrary Python fallback.
- Web Studio uses an inert template and a strict HTML whitelist, drops active/remote elements and attributes, then renders into an opaque-origin iframe with sandbox and a restrictive CSP. CSS rejects URL/@/escape/angle-bracket syntax. Export contains the same sanitized document. Drafts live in localStorage, separate from course progress.

## Part 6
Elite content extends existing lesson IDs with `elite: true`; existing progress schema is unchanged. Journeys use existing lesson/coding IDs and derive mastery from both flags. Original guides are stored in `static/articles.json` and export as Markdown. Connection check calls actual local assets and APIs. CLI diagnostics use an ephemeral server/database and runtime smoke tests, avoiding user data. Windows launch remains loopback-only.

## Part 7: Workshop
`engine/workshop.py` validates project files and ZIP archives, persists snapshots and checks revisions. Both the synchronous Workshop route and asynchronous `/api/workshop/start` use the same FIFO as Coding Lab. The browser polls and cancels jobs through `/api/code/poll` and `/api/code/stop`. The runner receives an event for active cancellation.

`engine/transfer.py` takes SQLite snapshots and validates profile transfers. The browser sends bounded chunks to `/api/profile` and restores the database in one transaction. The browser manages its Web Studio draft separately. The scripts in `static/` load directly from the local server. The editor adapter, job controls and profile transfer live in `editor.js`, `runs.js` and `profile.js`. Only a vendor upgrade requires rebuilding the editor bundle.

## Part 8: Mentor
`engine/mentor.py` uses `content/mentor.json`, public lesson explanations, first curated exercise hints, Python AST parsing and lightweight pattern rules. It receives only explicit user-provided context and reads progress for practice suggestions. `/api/mentor/ask` uses the existing loopback host/origin checks and bounded payloads. `/api/mentor/status` detects optional local models. `LocalModel` contacts only 127.0.0.1:11434, ignores proxies, refuses redirects and bounds output. It does not run code or model tools. The optional model path requires consent per request, excludes hidden tests and reference answers, and falls back to curated responses. UI output is escaped. No mentor-specific SQLite table is added, preserving existing data compatibility.

## Part 9 adventure
`engine/adventure.py` owns the additive SQLite tables `adventure_events` (unique kind/lesson; first completion date) and `adventure_profile` (single local profile). `Store.action` and `Coding.worker` write the first completion event in the same transaction as the solved flag. `GET /api/adventure` derives current/best streaks, daily/weekly totals, 14-day activity, XP, region/chapter mastery, achievements, existing boss challenges and avatar eligibility from these tables and existing progress; `POST /api/adventure/action` validates goal changes and unlocked skins. Existing dates are not fabricated; no changes to runtime isolation or curriculum. The browser fetches fresh adventure state on navigation and on demand.

## Part 10
Exercises retain language=python, with optional runtime=science to route specific jobs to scientific Python. Readiness separately reports science status. The trusted operator supplies a compatible package directory; a fixed allowlist of package trees is mounted read-only, then standard Python executes inside the existing chroot/namespaces/seccomp with bounded same-process threads and larger limits. Two fixed CSV assets are served by explicit paths; sample input is the same CSV. Ordinary Python uses its previous adapter.


## Part 11 additions
`engine/runner.py` detects four optional runtimes and verifies smoke runs; `engine/sandbox.py` supplies strict TypeScript compilation and Node execution, Go local standard-library compilation, PHP CLI and Ruby. New runtime code uses the existing namespaces, chroot and seccomp boundaries; no unsafe fallback. The Go-only compiler limits differ from runtime limits. `study_only` on lab content identifies unsupported languages and the browser disables execution. All existing progress IDs are preserved.


## Part 12
`engine/capstones.py` adds original bounded Workshop templates through the existing template map. The browser quiz runs only after trusted export; its DOM code is not evaluated by the application. New lessons use existing stable schema, Elite flags, revision bank and coding adapters.


## Part 13: Neural and applied AI curriculum
Two new courses reuse Python/science adapters, coding JSON, revision cards and stable lesson identifiers. New AI roadmap stages, adventure regions/bosses and two field guides use existing navigation. No sandbox or API changes other than version metadata.


## Part 14 — Full-stack web development
The standalone exported storefront separates browser UI, Python loopback HTTP API and SQLite data layer. It does not change the existing learner sandbox. React/Express are study guides.


## Part 15 extension
The existing course, revision, judge and Workshop schemas are reused without runtime or database changes. Five course regions and five boss mappings are added; the CSE journey references stable new IDs. SQLite examples operate on :memory: databases; OS, cache and network exercises are deterministic models rather than live system operations. The Systems lab is an original multi-file Python template with independent unit tests.


## Part 16
Bash uses /usr/bin/bash --noprofile --norc inside the existing isolated worker, retaining network and process restrictions, resource limits and chroot. No database schema changes. CSV report project uses existing multi-file Python Workshop. Lua/Dart are explicit unavailable adapters.

## Part 35 Rust

The existing job runner passes a trusted compiler prefix to the isolated worker. The worker uses the system installation or mounts the specified compiler, libraries and Rust sysroot read-only. rustc uses edition 2021 with GCC as linker. Only the compile phase permits a local AF_UNIX socket pair and reads for child startup reporting. Network creation and connection remain blocked. The compiled program uses the existing thread-only clone policy and resource limits. Readiness tests a real compile and run.

## Part 36 C# execution

The Mono worker uses the existing isolated job runner. A non-system Mono prefix is mounted read-only for the job. A read-only PID-only proc filesystem is mounted within the new PID namespace. Mono can signal threads only within its own thread group using tgkill. The runner denies network sockets and restricts the submitted program to same-process threads. Compilation uses mcs with explicit assembly references and no default response file. The executable runs in a separate bounded process within the same job.

## Part 37 Kotlin/JVM

The worker mounts only compiler JARs from the selected directory read-only and uses the existing Java runtime configuration. It invokes K2JVMCompiler directly on main.kt without a shell, script evaluation, a network dependency resolver or a compiler daemon. Compilation uses the extended compiler budget. A separate JVM launches MainKt with the working directory and standard library on its classpath. The existing job scheduler and SQLite progress keys remain in place.

## Part 38 PHP

The existing isolated PHP adapter still supports system PHP. An optional operator-configured PHP 8.4 prefix mounts only the CLI and its optional libargon2 dependency read-only. The worker uses -n, the existing job limits and the same namespace and seccomp restrictions. The JavaScript returns trace does not execute PHP. The local form lives separately from the grader.

## Part 39 Ruby

The Linux adapter runs Ruby in UTF-8 mode with external gems disabled. A separately configured Ruby prefix exposes only the runtime, shared library and standard library trees as read-only mounts. Normal installations retain the system adapter. The existing namespace, seccomp and resource controls apply to both configurations. The course guide uses an independent JavaScript queue trace. The local project implements the same event rules in Ruby.

## Part 40 Lua

The worker runs lua5.4 -E with the isolated filesystem and existing resource limits. An optional operator-provided binary is mounted read-only. The interpreter ignores Lua environment settings. The original lua-tables identifier remains intact.

## Part 41 Dart

The worker mounts the trusted SDK read-only and runs dartvm directly. A read-only proc mount in the private PID namespace supplies stack information. Existing threaded worker restrictions, network isolation, time and memory limits remain active. The original dart-lists lesson ID is preserved.

## Part 42 R

The worker mounts R home read-only, runs the executable directly with --vanilla --slave --no-readline and supplies a script file separately from standard input. R alone receives a 256-descriptor limit. Existing process and network restrictions remain active. Both original IDs r-vectors and r-missing are retained. Their fixed examples now have input-driven coding tests. Revisit saved solutions that use hardcoded values.

## Part 43 Data Science

The eight original IDs and grader exercises remain intact. The additional exercises use the existing Python and science workers. The scientific package allowlist includes cloudpickle for joblib. The worker still binds only recognized package trees read-only. No database change is required.

## Part 44 Machine Learning

The five original IDs and coding exercises are preserved. The new decision simulator selects the cutoff using only validation rows. The local project fits its scaler and logistic regression together on training rows. Neither the database schema nor runtime permissions change.

## Part 45 Deep Learning

The eight original lesson IDs and coding exercises are preserved. The interactive trace computes updated weights in tenths before reporting the new prediction to two decimal places. The standalone NumPy project uses a dense ReLU layer with binary cross-entropy. Neither the database schema nor runtime permissions change.

## Part 46 Applied AI

All four original Applied AI identifiers and exercises remain. The browser simulator displays the query terms, source overlap counts and routing decision. The standalone experiment compares distinct word overlap with expanded-vocabulary TF-IDF cosine scoring. The course map now shows curriculum coverage for all 28 paths independently of learner progress. No schema or permission changes are needed.
