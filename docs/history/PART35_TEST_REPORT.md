# Part 35 · Rust test report

## Linux x86-64 with rustc 1.85.1

- 52 examples, 52 prediction snippets and 176 coding cases passed in the isolated runner. Each original fixed-output exercise has one case. The 50 new exercises each have at least three. See part35-references.log. To repeat on a configured Linux host run `CQ_VERIFY_RUST=1 python3 tests/test_part35.py`.
- All 29 selected regression checks passed, including a rejected move, restricted file, network and subprocess operations, wrong and accepted submissions, reopened progress, course structure and revision checks. See part35-regression.log.
- Chromium over local HTTP passed simulator step, process-all, custom input, reset and page-width checks at 360, 768, 1366 and 1920 pixels. It submitted the capstone at desktop width and visited the first lesson of all 28 courses. See part35-browser.log and tests/part35_browser.py.
- Three local Rust tests passed for grammar, rejected commands and 24 combinations of commands. The CLI matched all three README examples.
- The build compares all non-Rust courses and exercises with v0.34, validates catalog IDs and checks both ZIPs for corruption. Earlier courses received selected regression checks only.

## Limits

This release verifies single-file Rust 2021 programs using the standard library on Linux. Install the toolchain separately. Native Windows execution, WSL2, other Rust installations and non-x86 platforms were not tested. Cargo dependencies, async runtimes, unsafe Rust and multi-file Rust Workshop support are outside this release. The interactive trace is a JavaScript teaching aid. Grading uses rustc and checks output. Implementation choices and independent briefs need self-review.
