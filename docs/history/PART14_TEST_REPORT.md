# Part 14 verification — v0.14.0

## Scope
11 new original lessons, 22 reference snippets, 29 coding cases, 88 hints, 11 revision cards and quiz questions, two field guides, one standalone full-stack capstone. No runner or isolation rules changed. Existing lesson identifiers retained.

## Measured results
- All 51 new isolated reference executions passed across two batches. First run reached its external time limit after 38 successful checks; second batch included overlap and verified remaining cases. See part14-tests.log and part14-tests-final.log.
- Four new Part14 unittest methods passed in the final focused batch (content, isolated references, storefront tests, accepted coding submission and HTTP progress). The embedded storefront's four additional tests passed, covering validation, atomic rollback, persistence and real HTTP routes including invalid Host/Origin and private database route rejection.
- 29 focused previous regression tests passed across two runs. First run: 28 passed, one failure because adding HTML lessons changed the expected XP from 100 to 200. Updated only the stale assertion to 50 * len(ids), rerun passed. See part14-regression.log and part14-regression-fix.log.
- Chromium component workflow with real HTTP relays passed: backend course, full-stack roadmap, React guide download, Workshop template creation and ZIP export with exact file comparison, storefront add/remove cart items, checkout (₹180), inventory update, order history, refresh, and responsive widths 360/768/1366/1920. Initial test bridge assignment erroneously invoked its own function; corrected the test and reran. See part14-browser-final.log. Actual screenshot shows a successful order.
- Direct browser localhost navigation returned ERR_BLOCKED_BY_ADMINISTRATOR; real HTTP relay is not direct browser HTTP acceptance.
- Cumulative historical verification: 242 reference snippets and 347 coding cases across releases; previous full curriculum not rerun. Eight study-only coding challenges remain unverified.

## Limitations
HTML/CSS checks are structural only; they do not verify attributes, exact nesting or rendering. Node executes logic exercises, not DOM. The storefront runs as a separate trusted exported localhost application (no package dependencies), not within the sandbox. It is a learning baseline, not automatically graded or production-ready; no authentication, real commerce, payments or personal data. React/Express conceptual guide only. Windows/WSL2 and independent security audit remain pending.

## Reproduce
`python -m unittest discover -s tests -p test_part14.py -v`
`python tests/part14_browser_test.py --component` (requires Chromium and Playwright)
`python tests/part14_browser_test.py` (direct acceptance in compatible environment)
Export the storefront and run `python -m unittest -v test_store` in its extracted folder.
