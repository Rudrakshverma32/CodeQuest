# CodeQuest Part 29 verification

Backend Web Development expanded from four to 52 lessons across 12 chapters. The catalog has 898 lessons across 30 courses. Twelve have complete core paths within their declared scope.

## Results on Linux

| Check | Result |
|---|---|
| Python reference runs | 302 passed across 52 examples, 52 prediction snippets and 198 lab cases |
| Selected regression tests | 73 passed including prior course checks, progress, grading, Workshop execution and project export |
| Rendering checks | All 12 scripts for Parts 18 through 29 passed |
| CodeQuest in headless Chromium over localhost HTTP | Checked course layout at widths 360, 768, 1366 and 1920. Revealed a hint, submitted a solution, navigated to the worked example, downloaded the guide, ran the Workshop project and exported it |
| Standalone HTTP | Five tests passed for routes, validation, restart and replay, last-unit contention and simultaneous retry |
| Standalone order form in Chromium | Checked widths 360, 768 and 1366. Verified 201 creation, 200 replay, 409 key conflict, fresh key and 409 insufficient stock |
| Learner entry | Unfinished starter raised the intended error. Substituting solution.py into a temporary copy of practice.py passed CHECK and the five HTTP tests in practice mode |
| Compatibility | All 29 other course definitions, previous lab records and earlier revision cards preserved. All 898 lesson IDs have a lab and card |
| Project | All 10 standalone files match the Workshop template |

## Interpreting the tests

Two clients send orders for the final BAG under one fictional customer. Distinct keys yield a 201 and a 409. Matching keys yield a 201 and a 200 with identical receipts. A separate test restarts the local server against the same temporary database, reads the receipt from Location and repeats the request. Offline checks include a simulated exception between writes and a catalog price change after sale.

The automated lab judge compares output. It cannot establish how a learner implemented a solution. The access and resilience models are exercises, not live authentication or infrastructure tests. No production load tests, native Windows or WSL2 runs were performed. Prior release test counts in the manifest include historical verification.

## Reproduce

Run from CodeQuest on a compatible Linux system with the runner dependencies. The optional browser checks require Playwright and Chromium.

```sh
python3 -m unittest discover -s tests -p test_part29.py -v
node tests/part29_render_test.js
python3 tests/part29_browser_test.py
```

Run from the extracted THREADLY_Order_API folder using Python 3.10 or later.

```sh
python3 main.py
python3 test_http.py
python3 test_browser.py
```

Logs are in docs under part29. Part 28 source SHA-256 is `416a6aa5a51952cfa80baa9e3d00b5c1c80e6ec3027b3a206632c853377c414d`.
