# CodeQuest Part 26 · TypeScript · v0.26.0

Built from CodeQuest_Part_25_v0.25.zip with SHA-256 `635167ad26fce938bd6b28c779f7db91a1d63698ce4b2b8184f5eb30c10007d2`.

The TypeScript path grew from 2 to 100 lessons across 15 chapters. The bank includes 23 beginner, 35 intermediate, 32 advanced and 10 expert-oriented lessons. Each has an example, a prediction, a coding lab and one revision item. New material includes 98 labs, 303 additional coding cases, 50 independent challenges, 10 guided project briefs, three checkpoints and three final assignments. THREADLY inventory includes a starter and worked implementation.

C, C++, Python, DSA, Java, HTML, CSS, JavaScript and TypeScript have complete core paths within their declared scopes. The remaining 21 courses are partial. SQL is next.

## Measured on Linux

| Check | Result |
|---|---|
| Strict TypeScript batch compilation | 300/300 modules |
| Teaching examples | 100/100 passed |
| Output predictions | 100/100 passed |
| Coding cases | 309/309 passed |
| Selected regressions | 59/59 passed |
| Template suites for Parts 18–26 | 9/9 passed |
| Direct Chromium HTTP test | Course, four widths, hints, grading, guide download, multi-file run and ZIP download passed |
| Native Windows and WSL2 | Unverified |

The original PATH lacked tsc. A temporary TypeScript 5.9.3 installation was used with Node 24.24.0. The system Chromium launcher pointed to a missing binary. A separate Chromium 131.0.6778.0 headless executable ran over real loopback HTTP without a relay. Dependencies are not included in the ZIP.

The reference suite compiled trusted course examples, predictions and solutions with strict checking, ES2020 and forced independent modules. The isolated JavaScript runner then executed emitted files on 509 cases. This avoids recompiling each solution for every input. New teaching outputs were captured from emitted code. Coding expectations were written separately. Representative TypeScript submissions and the multi-file project also ran inside the isolated TypeScript adapter. Invalid assignments, unknown member access, readonly mutation and a broken imported file produced compiler errors. The judge rejected an incorrect implementation and saved a corrected answer across sessions.

The separate exported project compiled with tsc -p . and passed the 17-command suite and sample stream. All previous labs and revision items matched Part 25. Original TypeScript lesson content was preserved with chapter assignments updated.

## Reproduction

- From the project root run python tests/part26_references.py for batch checks of trusted sources.
- Run python -m unittest discover -s tests -p test_part26.py -v and node tests/part26_render_test.js.
- For Playwright use python tests/part26_browser_test.py with a working Chromium installation. The course was checked for horizontal overflow at 360, 768, 1366 and 1920 pixels. These checks do not cover every interaction or browser.
- The regression suite is selective. See docs/part26-*.log for results.

TypeScript labs use strict ES2020 and CommonJS with limited console and require declarations. Workshop accepts root main.ts and its local imports. Output tests cannot prove algorithm choice, absence of casts or type safety at external boundaries. The challenges and project briefs are self-assessed. The inventory capstone includes starter and reference code. Frameworks, deployment and specialist compiler internals need further study. Browser checks ran on Linux with Chromium. Native Windows and WSL2 remain unverified.

## Earlier browser workflows retested on Part 26

HTML, CSS and JavaScript passed their direct HTTP browser scripts against this release. The CSS check included the 359px and 360px boundary. The previous THREADLY cart also passed its separate Chromium test for layout, prices, restore, limits, focus and local requests. Earlier reports describe earlier runs. These are new results for the cumulative app and the previous exported cart.
