# CodeQuest Part 30 verification

Operating Systems grew from four to 52 lessons in 12 chapters. The cumulative catalog has 946 lessons across 30 courses. Thirteen have complete core paths in their stated scope.

## Results on Linux

| Check | Outcome |
|---|---|
| Python reference runs | 290 passed across 52 examples, 52 prediction snippets and 186 lab cases |
| Selected regressions | 77 passed including progress persistence, both grading outcomes, Workshop and ZIP export |
| Simulator comparison | 600 matches across 100 seeded workloads, three CPU policies and two memory policies |
| UI rendering | All 13 scripts from Parts 18 through 30 passed |
| Headless Chromium over HTTP | Course layout at widths 360, 768, 1366 and 1920. Simulator at 360, 768 and 1366. Tested stepping, presets, changes of quantum and frame count, invalid input, hints, grading, guide navigation, download and Workshop run and export |
| Prior content | Compared all 29 other course definitions, all older labs and all prior revision cards to Part 29. Verified matching IDs for all 946 lessons, labs and revision cards |
| Project | All 7 standalone files match the Workshop template. The embedded JavaScript and CSS match the standalone version |
| Extracted standalone ZIP | Passed offline Chromium at 360 px, idle ticks and SJF selection. Starter failed as intended and reference substitution passed CHECK with the sample workload |

## What the simulator checks cover

The browser algorithm advances one tick at a time. Python dispatches a whole slice at a time. The comparison checks CPU ownership including idle ticks, start and completion times, merged page sequence, hits, frame order and fault totals. Agreement is a consistency check. Hand-calculated cases also cover boundary arrivals and replacement behavior.

Two jobs with AAA and BBB in one frame cause six faults at quantum one and two faults at quantum three. B first runs at ticks one and three respectively. With FIFO the reference string 123412512345 has nine faults with three frames and ten with four.

## Reproduction

Run from CodeQuest on compatible Linux. The comparison uses Node. The browser test uses Playwright and Chromium.

```sh
python3 -m unittest discover -s tests -p test_part30.py -v
python3 tests/part30_compare.py
node tests/part30_render_test.js
python3 tests/part30_browser_test.py
```

Logs are in docs under part30. The simulations do not measure a live kernel. The judge compares outputs and cannot establish which algorithm a learner used. Windows and WSL2 were unverified. Earlier release totals include historical checks. The complete historical suite was not repeated.

Part 29 source SHA-256 is `029daa1adeef7a1aef31753e715995157893c4dbdfc94cce440a91ba7f32927e`.
