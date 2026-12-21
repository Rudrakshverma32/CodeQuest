# CodeQuest v0.8 — actual test report

## New functionality
- `part8-mentor-tests.log`: 8/8 tests passed on final source. Tested curated retrieval, contextual hints, real HTTP endpoint and origin rejection, heuristic review without execution, progress-based recommendations, input bounds, mocked model protocol and consent/fallback.
- `part8-browser.log`: Chromium component workflow with real HTTP relay passed on final source. All five modes, model detection (daemon unavailable), clear, real isolated Python runtime error handoff, Workshop file context, and four viewport widths (360, 768, 1366, 1920). No page errors. Screenshot: `pixel-mentor.png`.
- `part8-browser-initial.log`: Initial test selected README.md rather than main.py and incorrectly expected Python context. Selecting the intended file resolved the test failure; the mentor correctly classified README as general.
- `part8-direct-browser.log`: direct browser HTTP failed with `net::ERR_BLOCKED_BY_ADMINISTRATOR`. Not a pass. Component bridge uses actual Python HTTP, not direct Chromium networking or real browser storage.
- Ollama is not installed. Model selection protocol and fallback verified using mocks only; no inference, actual model latency/memory or Windows/WSL2 compatibility tested.

## Regression scope
`part8-regression.log`: wider run excluded 3 expensive full reference suites; interrupted by execution tool timeout during Java restriction test, after 21 successful tests (8 mentor and 13 previous). `part8-extra-regression.log`: 7 additional distinct earlier checks passed (academy, roadmap, revision, Workshop persistence and ZIP). Thus 28 distinct tests completed successfully across runs, including 8 new and 20 prior. The full 41-test suite was not completed in v0.8. The new module does not modify runner or course content. Part 7 verified 130 reference snippets, 183 isolated cases and 33/33 backend tests; these are historical results, not fresh v0.8 passes. Other prior browser suites were not rerun this release. No independent security audit. Windows/WSL2 remains unverified.
