# CodeQuest Part 25 · JavaScript · v0.25.0

Built from CodeQuest_Part_24_v0.24.zip with SHA-256 `7821d9321ba2def07146b67e8b626c2789077654ca9e46a2b191c3bb3eb217f0`.

The JavaScript course grew from 9 to 100 lessons in 15 chapters. It contains 17 beginner, 37 intermediate, 32 advanced and 14 expert-oriented lessons. Each has a worked example, output prediction, coding lab and revision question. The 91 new labs add 324 cases. The practice guide adds a quick reference, 50 independent challenges, 10 guided project briefs, 3 checkpoints and 3 final assignments. The THREADLY cart extends the CSS storefront and includes reference code and starter files.

C, C++, Python, DSA, Java, HTML, CSS and JavaScript have complete core paths within their declared scopes. The remaining 22 courses are partial. TypeScript is next.

## Measured results on Linux

| Check | Result |
|---|---|
| Teaching examples | 100/100 passed |
| Output predictions | 100/100 passed |
| Coding reference cases | 352/352 passed |
| Selected regressions | 54/54 passed |
| Template rendering suites for Parts 18–25 | 8/8 passed |
| Cart event and storage simulation | Passed |
| Playwright application and storefront scripts | Both blocked at launch. The Chromium wrapper could not find /usr/lib/chromium/chromium |
| Windows and WSL2 | Unverified on this Linux host |

The first complete run found one incorrect expectation for empty Promise.any input. The mission requires null on failure. After correcting the expected value the full set passed. New example and prediction outputs were captured with local Node and checked again inside the isolated runner. New coding test expectations were specified independently. The judge rejected a wrong delivery implementation, accepted the reference and persisted its result. HTTP creation, export and ZIP round-trip passed. The reference main.js tests ran in Workshop. A separate Node harness simulated form submission, delegated clicks, quantity limits, focus requests, clear, restore, corrupt data and denied storage. Static checks verified both pages, style and script links, sizes, unique IDs and anchors. All previous exercises and revision items matched Part 24. Original JavaScript lessons retained their content with chapter assignments updated.

## Limits and reproduction

Node runs graded JavaScript. The browser chapter uses data transformations, mock status codes and event records for terminal practice. Real DOM, storage, focus, layout and network behavior require independent browser testing. Output grading cannot prove a requested algorithm or complexity was used. The 50 extra challenges and 16 project assignments are self-assessed. THREADLY has a starter and worked solution. Frameworks, deployment and live service integration remain outside this core path.

The regression suite is selective. The simulation does not verify a real browser or assistive technology. See the part25 logs in docs.

- Run `python -m unittest discover -s tests -p test_part25.py -v` and `node tests/part25_render_test.js` at the project root.
- With the cart extracted, run `node tests/part25_cart_test.js /path/to/THREADLY`.
- With Playwright and a working Chromium installation run `python tests/part25_browser_test.py` and `python tests/part25_cart_browser.py /path/to/THREADLY`.
