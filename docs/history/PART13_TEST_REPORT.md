# Part 13 verification — v0.13.0

## Scope
Part 12 archive extended by 12 original lessons (8 Deep Learning, 4 Applied AI), 12 theory and 12 coding challenges, 96 hints, 12 revision/quiz items, three mini-projects, two study guides and two adventure regions. No code runner or isolation rules changed. Existing learner identifiers remain unchanged. Updated cumulative-size/version assertions and corrected the stale UI release label.

## Measured results
- All 60 new isolated reference executions succeeded (24 lesson snippets and 36 coding cases). First run printed 55 successful cases before its external 20-second time limit; the five remaining XOR runs passed in the second batch. See `part13-tests.log` and `part13-xor-tests.log`.
- All four new Part 13 unittest methods passed in the final XOR-focused run, including content validation, HTTP payload/version and a real accepted XOR submission with progress and daily quest credit. `CQ_PART13_IDS=dl-xor` narrowed the reference method for that run; see previous batch for other references.
- 26 focused existing regression tests passed (core progress, hints, notes, HTTP, revision, Elite Academy, mentor, adventure, curriculum structure). See `part13-regression-final.log`. Initial selection had an incorrect test class name; corrected selector, no functional assertions removed.
- Five further existing tests passed (runner isolation, scientific missing-dependency handling, filesystem/network/process restrictions plus PNG generation, content and existing CSV HTTP access). See `part13-security-regression.log`. Total: 31 previous focused tests and four new tests passed across completed runs.
- Chromium component workflow against actual Python HTTP relay passed: Deep Learning course, reveal hint, real XOR submission, widths 360/768/1366/1920, AI roadmap, guide export, real retrieval submission and no page errors. Earlier two attempts stopped on incorrect heading selectors; final log `part13-browser-final.log`. Screenshots were captured before correcting the static release label from v0.10 to v0.13.
- Direct Chromium navigation to localhost returned ERR_BLOCKED_BY_ADMINISTRATOR. Component relay is not direct browser HTTP acceptance.
- 318 coding cases and 220 reference snippets have been verified across releases; earlier complete curriculum was not rerun here. Eight study-only coding cases remain unverified.

## Neural training example
XOR predictions and mean training binary cross-entropy (fixed initialization, batch gradient descent): 0 epochs: 0 0 0 0 / 0.691; 100 epochs: 0 1 1 0 / 0.485; 1000 epochs: 0 1 1 0 / 0.012. These are training results on four synthetic rows, not held-out evaluation.

## Test environment / limitations
Linux namespace sandbox. Optional scientific package tree was configured via `CQ_SCIENCE_PACKAGES` to a temporary test copy of installed packages. The container's notebook-specific Matplotlib instrumentation was removed from that copy only; original installed files were not edited, and the copy is not distributed. Ordinary scientific installation is described in SCIENCE_SETUP.md. No PyTorch/TensorFlow adapter or real inference, no GPU, no generated text or full transformer; conceptual study guides only. Retrieval is lexical. No Windows or WSL2 machine was available. Full historical reference rerun and independent security audit are outstanding. No claim of complete master curriculum or universal correctness.

## Reproduction
Install compatible science dependencies per SCIENCE_SETUP.md. From application directory:
`python -m unittest discover -s tests -p test_part13.py -v`
`python tests/part13_browser_test.py` (direct acceptance in a compatible environment)
`python tests/part13_browser_test.py --component` (requires Playwright and Chromium; test relay only)
