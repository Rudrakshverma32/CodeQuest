# CodeQuest Part 27 verification

The cumulative release expands SQL from four to 100 lessons in 16 chapters. Each has a lab, a prediction task and a revision card. The catalog now has 802 lessons across 30 courses. Ten have complete core paths.

## Results on Linux

| Check | Result |
|---|---|
| SQLite reference runs | 500 passed across 100 examples, 100 predictions and 300 grading cases |
| Selected regression suite | 65 passed, including progress persistence, incorrect and correct answers, rollback, inventory limits and Workshop HTTP |
| Legacy SQL restrictions | 1 test passed separately |
| UI rendering | All ten scripts for Parts 18 through 27 passed |
| Headless Chromium over direct localhost HTTP | Passed at course widths 360, 768, 1366 and 1920. Opened the product table, revealed a hint, submitted sales and transfer solutions, downloaded a guide and exported a running Workshop project |
| Standalone project | Unfinished report failed CHECK as intended. Replacing the report with the solution in a temporary copy passed A, B and C |
| Compatibility | Compared all 29 other courses and their labs against Part 26. Prior revision cards and SQL reference solutions were preserved. All 802 lesson IDs match the lab and revision sets |
| Packaging | All 11 standalone project files match the Workshop template |

The sales audit checks each product against a separate Python calculation. A retained seven units worth ₹5,346 after ₹1,300 in refunds on ₹6,646 of paid sales. B retained ten units worth ₹7,646. C retained two units worth ₹500. On A, SQLite changed from a scan and temporary sort to a covering index search. Plan choices can vary by version and data.

## Reproduce from CodeQuest on Linux

Run the following with the project dependencies available. The browser test uses Playwright and Chromium.

```sh
python3 -m unittest discover -s tests -p test_part27.py -v
PYTHONPATH=tests:. python3 -m unittest -v test_part5.Part5.test_sql_restrictions
node tests/part27_render_test.js
python3 tests/part27_browser_test.py
```

See the part27 logs and screenshots in docs. Most reference outputs were prepared with SQLite itself. The 500 checks establish repeatability against those outputs. Separate checks cover revenue reconciliation and inventory transfers. Grading compares outputs or final inventory and cannot prove which technique was used. Other SQL engines, production workloads, native Windows and WSL2 were unverified. Earlier courses were checked for content preservation without re-running every historical exercise.

Part 26 source SHA-256 is `0a7eaeed708409a34e9dd2b792eb29cf6ae85fc9f166caf7234d7a7368dedcf6`.
