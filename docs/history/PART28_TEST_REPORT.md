# CodeQuest Part 28 verification

The cumulative release expands DBMS from four to 52 lessons across 12 chapters. Each lesson has a lab, a prediction task and a revision card. The catalog contains 850 lessons across 30 courses. Eleven have complete core paths.

## Results on Linux

| Check | Result |
|---|---|
| Python and SQLite reference runs | 278 passed across 52 examples, 52 predictions and 174 grading cases |
| Selected regression suite | 69 passed including prior course checks, notes, wrong and correct submissions, Workshop execution and HTTP export |
| UI rendering | All eleven scripts for Parts 18 through 28 passed |
| Headless Chromium over direct localhost HTTP | Course widths 360, 768, 1366 and 1920 passed. Revealed a hint, submitted the campus lab, navigated to a worked design, downloaded a guide and exported a running Workshop project |
| Standalone project | Unfinished practice.py raised the intended error. Copying solution.py into practice.py in a temporary directory passed CHECK |
| Compatibility | Compared all 29 other courses, every existing lab and all prior revision cards against Part 27. All 850 lesson IDs match the lab and revision sets |
| Packaging | All 5 standalone project files match the Workshop template |

## What the concurrency test establishes

The first SQLite connection reserves the final DB seat before committing. The second connection encounters a lock. A retry after commit returns unavailable. Repeating the winning enrollment returns duplicate. Two OS enrollments succeed. The audit ends with one DB enrollment, two OS enrollments and zero remaining seats. The project also checks rollback after a simulated interruption and an invalid foreign key. It compares audit results after copying the database into a fresh connection.

## Reproduce from CodeQuest on Linux

The browser check uses Playwright and Chromium. A compatible local runner is required.

```sh
python3 -m unittest discover -s tests -p test_part28.py -v
node tests/part28_render_test.js
python3 tests/part28_browser_test.py
```

The part28 logs are in docs. Worked examples and prediction traces reuse solution algorithms with different inputs, so the check count includes related cases. Controlled interleaving and in-memory restore do not measure production contention or power failure recovery. Design work is self-assessed. Native Windows, WSL2 and external database servers were unverified. Prior releases' full historical suites were not rerun.

Part 27 source SHA-256 is `301e09bdae83fa3e7e963bb69bde1005d6920770ff3b0a41ef30e3b2ea32d95b`.
