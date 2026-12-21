# Part 11 test report — v0.11.0

## Results actually run in this release
- `python -u tests/test_languages.py`: 6/6 passed in 86.343 seconds. Includes 40 isolated reference runs (16 example/trace snippets, 24 coding cases) across TypeScript, Go, PHP and Ruby; missing runtime/preview guards; real Ruby judging and persistence; HTTP bootstrap; filesystem/network/process restriction probes; TypeScript type-checking error. Log: `part11-language-tests.log`.
- Focused regression: 23/23 passed in 6.754 seconds. Core content/schema, progress and duplicate attempts, hints/notes/bookmarks, HTTP guard checks, revision API, mentor, adventure, curriculum structure. Log: `part11-focused-regression.log`.
- Chromium component browser workflow with real HTTP relay: passed. 19 course cards, TypeScript accepted submission, hints, Rust study-preview guard and solution reveal, 19 adventure regions, no horizontal page overflow at 360/768/1366/1920 widths. Log: `part11-browser-rerun.log`; screenshots `part11-courses.png` and `typescript-lab.png`.
- Direct Chromium navigation: blocked with `net::ERR_BLOCKED_BY_ADMINISTRATOR`. Log: `part11-direct-browser.log`. Relay tests use actual HTTP backend through a Python bridge, not direct browser network transport.
- JavaScript syntax check and Python compile check passed.

## Fixes and incomplete checks
- Go's standard-library compiler initially exceeded the 8 MiB compiler output cap. The Go-only compiler receives 32 MiB file cap and 256 MiB private tmpfs, with longer compile-only limits; existing execution bounds and isolation are retained. See LANGUAGE_SETUP.md.
- First browser test dismissed the solution-reveal confirmation, so the solution was not displayed. Corrected the test to accept the confirmation. The subsequent complete component workflow passed.
- A broad core reference run was stopped in favor of focused regressions and new isolated reference tests; it is not counted as a completed run. The full cumulative reference and backend suites were not rerun. Existing verified counts are inherited from prior releases, not represented as newly measured.
- Rust, C#, Kotlin, R: eight introductory study-preview lessons and eight proposed coding cases, not runtime-verified. Run/Submit are disabled. No claim that local compiler installation enables these languages.
- Native Windows, WSL2, actual Ollama inference, independent security audit remain outstanding. No unsafe execution fallback.

## Cumulative content
19 courses, 94 lessons, 94 output questions and 94 coding or study exercises, 752 hints, 62 flashcards and assessments, 13 mini-projects. 254 configured cases: 246 verified across releases (222 prior + 24 new); eight preview cases unverified. 172 example/trace snippets verified across releases (156 prior + 16 new). 16 new preview example/trace snippets unverified. All course curricula remain partial.
