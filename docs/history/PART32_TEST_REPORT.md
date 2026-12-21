# Part 32 · Software Engineering & System Design

The full release contains 28 courses and 989 lessons. The 14 completed core paths include this applied course. The other 14 courses still have partial curricula.

## Checks on Linux

- All 104 lesson examples and prediction traces and 206 coding cases for the 52 lessons ran in the isolated Python runner. See part32-references.log.
- Chromium over local HTTP checked course layout at 360, 768, 1366 and 1920 pixels, grading, a hint, navigation, forward and backward steps, reset, workshop creation, execution and ZIP export. See part32-browser.log.
- The catalog test used a temporary database with saved notes and archived course records. All first lessons and journey links were checked. Thirteen previous rendering suites passed.
- The 84-test regression selection passed 82 checks initially. A Java run exceeded its time limit while other checks ran. The advanced-lesson count assertion expected 421 instead of 422. After correcting the count, both tests passed separately, including the unchanged Java check. See part32-regression.log and part32-recheck.log.

## Limits

These checks cover the new course and selected regressions. They do not rerun every historical programming exercise. Windows and WSL2 were not tested. The reservation simulator illustrates a deterministic schedule. The project uses in-memory state and has no production synchronization, external payment system or persistent store. Design reviews use self-assessment.
