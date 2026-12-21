# CodeQuest Part 24 · CSS · v0.24.0

Built from CodeQuest_Part_23_v0.23.zip with SHA-256 `6de5eb687bc7e038e31f4d5d09a1e9ae23d25e02474ad552e60ace0ec8a51fca`.

The CSS course grew from 4 to 50 lessons across nine chapters. Each lesson has a worked example, a prediction exercise, a coding lab and a revision question. The 46 new labs add 138 source checks. Eight more checks extend the original four labs. Each solution runs in three modes on the same stylesheet.

C, C++, Python, DSA, Java, HTML and CSS have complete core paths within their stated scopes. The remaining 23 courses are partial. JavaScript is next.

## Measured results on Linux

| Check | Result |
|---|---|
| Worked examples | 50/50 passed |
| Prediction snippets | 50/50 passed |
| CSS solution checks | 150/150 passed |
| Selected regressions | 49/49 passed |
| Template rendering suites for Parts 18–24 | 7/7 passed |
| Direct Playwright test | Blocked before page navigation. The Chromium launcher could not find /usr/lib/chromium/chromium |
| Windows and WSL2 | Unverified on this Linux host |

Reference reports were generated with the course parser. An independent hand-written expected result checks all three report modes for a media query. Five malformed stylesheets were rejected. A wrong value failed submission, the corrected draft passed and progress persisted. The template tests check preview markup, sandbox settings and rejection of markup and imports. The local HTTP test created and exported THREADLY. Both starter and reference documents passed link and structure checks. An independent lxml check verified the illustrated cards, size links, stylesheets and table rows. All previous revision items, non-CSS courses and non-CSS labs were preserved. Original CSS solutions remain unchanged.

## Limits and reproduction

The CSS checker compares selector paths, property names and complete source reports for the taught subset. It preserves declaration order and some internal spacing. Equivalent alternatives may fail. It does not validate arbitrary CSS or calculate layout, the cascade or accessibility. The CSS lab preview uses a sandboxed sample document and excludes imports, URLs, markup and backslashes. The separate Web Studio retains its earlier restrictions. Browser behavior and the independent project rubric require manual review.

The regression run covers selected tests. Browser-to-server integration, rendered widths, keyboard navigation, print, reduced motion and visual quality remain unverified. The planned browser checks include the 359px and 360px breakpoint boundary. See the four part24 logs in docs.

From the project root run `python -m unittest discover -s tests -p test_part24.py -v` and `node tests/part24_render_test.js`. With Playwright and a functioning Chromium installation run `python tests/part24_browser_test.py`.
