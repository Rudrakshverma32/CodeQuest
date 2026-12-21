# Test report — v0.1.0
Environment: Linux container, Python 3.13.5, Node 22.16.0, GCC/G++, Chromium and Playwright available. The application itself requires only Python and a browser.

| Test area | Actual result |
|---|---|
| Python unittest suite | PASS — 7 tests |
| Content execution | PASS — 18 bundled snippets (9 lesson examples + 9 questions) executed; output checked |
| Backend routes and SQLite | PASS — progress persistence, hints, solutions, invalid requests, bookmarks, duplicate-XP prevention basis, cross-origin/host rejection |
| JavaScript syntax and JSON parse | PASS |
| Chromium component workflow | PASS — using isolated document with API bridge and simulated browser storage |
| Responsive component layout | PASS — checked at 360x800, 768x1024, 1366x768, 1920x1080; no horizontal page overflow |
| Full Chromium localhost HTTP E2E | BLOCKED — ERR_BLOCKED_BY_ADMINISTRATOR; no pass claimed |
| Real browser localStorage reload | NOT VERIFIED in standalone harness; actual E2E blocked |
| Windows startup/installation | NOT RUN — Windows not available |
| Full OS-level offline and security audit | NOT RUN; no external asset references in current application; component test does not exercise HTTP transport |

During testing, SQLite connection cleanup emitted ResourceWarning. Fixed with a context manager that closes connections; final core run passed with ResourceWarning treated as an error. The first full browser failure log is retained. The component harness does not bypass the browser's navigation policy: it tests an isolated about:blank document without navigating to the blocked localhost address. Its API bridge calls the real SQLite store; HTTP is tested separately via Python. Screenshots are from the actual DOM component harness. No arbitrary user-code sandbox exists in this version.

Raw logs: `core-test.log`, `browser-test.log`, `component-test.log`.
