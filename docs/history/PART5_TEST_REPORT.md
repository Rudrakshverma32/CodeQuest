# CodeQuest v0.5.0 — Part 5 test report

Scope: cumulative Parts 1–5, new Java, JavaScript, SQL, HTML and CSS foundations, static Web Studio, and the existing learning platform. This is an incremental build, not a complete professional curriculum or an audited sandbox.

## Executed results

| Check | Result | Evidence |
|---|---|---|
| Core regression including reference examples | 7/7 passed | part5-core.log |
| Isolated coding engine regression including every reference case | 7/7 passed | part5-coding.log |
| Curriculum schema and independent reference execution | 2/2 passed; 118 snippets and 164 exercise cases | part5-content.log |
| Revision schema and actual bootstrap HTTP response | 2/2 passed | part5-revision.log |
| New adapters, restrictions, persistence | 6/6 passed on corrected rerun | part5-security-rerun.log |
| New subject and Web Studio browser workflows | Passed, component bridge | part5-browser.log |
| Previous dashboard, theory and settings | Passed, component bridge | part5-ui-regression.log |
| Previous coding editor and projects | Passed, component bridge | part5-editor-regression.log |
| Previous visualizer and revision | Passed, component bridge | part5-visualizer-regression.log |
| Direct browser HTTP test | Blocked by environment administrator policy | part5-http-ui.log |
| Windows/WSL2 execution and installation | Not verified | No Windows/WSL2 environment |

The 164 isolated exercise cases include 135 prior cases and 29 newly added cases. Java 21, Node 22, GCC/G++, Python and SQLite ran on the actual Linux environment. HTML and CSS cases are structural report checks. All eight execution/check adapters returned successful smoke-test results. The six new backend tests covered Java/JS filesystem/network/subprocess restrictions, syntax/compilation failures and infinite loops, read-only SQL restrictions, structural checks, and submission/hint persistence. The initial Java network test expected an Exception; the blocked socket instead caused ExceptionInInitializerError. The test was corrected to catch that error (the runtime security policy was not loosened) and all six tests passed. Initial log retained as part5-security.log. These checks are not an independent security audit.

The Chromium tests used real backend calls through a test bridge rather than HTTP navigation. They submitted solutions for each new subject, checked hints and downloaded filenames, rendered CSS, removed active/remote markup and attributes, blocked URL CSS, saved a draft, exported sanitized HTML, reset, navigated to courses and checked four viewport widths without JavaScript page exceptions or observed external requests in the tested flows. A separate Chromium meta-CSP smoke test verified that the sandboxed srcdoc preview rendered styled content under the parent CSP directives (excluding frame-ancestors, which is header-only). This is not a full browser HTTP or persistent browser storage audit. Backend HTTP tests independently exercised real local HTTP endpoints. The direct browser test encountered ERR_BLOCKED_BY_ADMINISTRATOR, so end-to-end browser HTTP is not claimed as passed.

## Reproduce

From the project directory, with compatible Linux runtime prerequisites installed:

```sh
python -m unittest discover -s tests -p 'test_*.py' -v
python tests/browser_test.py --component
python tests/coding_browser_test.py
python tests/part4_browser_test.py --component
python tests/part5_browser_test.py --component
# On a system that allows localhost Chromium navigation:
python tests/part5_browser_test.py
```

The browser tests require locally installed Playwright and Chromium; the application itself does not. Full OS offline and adversarial sandbox audits, native Windows execution, WSL2, and full curriculum completion remain outstanding. See KNOWN_LIMITATIONS.md.
