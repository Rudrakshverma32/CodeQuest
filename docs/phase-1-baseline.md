# CodeQuest 0.46.0 test baseline

The starting point is the Windows archive imported in `a8d0c16`. This run used
Windows 11 build 22631, Python 3.13.2 and Node 26.7.0. No learner database
was imported. The archive includes a native desktop runner. Diagnostics query
that runner directly on Windows, while the test suite defaults to the Linux
isolation adapter. A successful diagnostic does not verify execution.

| Command | Observed result |
| --- | --- |
| `py -3.13 -B tools/diagnose.py` | Exit 0. Loopback HTTP, assets, bootstrap, temporary write and read-back passed. |
| `py -3.13 -B -m unittest discover -s tests` | Exit 1. Ran 226 tests in 961.116s. 5,378 failures, 207 errors, 13 skips. |
| `py -3.13 tests/run_all.py` | Exit 1. 16 failed commands or prerequisites. Discovery took 920.605s and produced the same 5,585 failure and error headings, including repeated subtests. |
| `py -3.13 -B -m unittest discover -s tests -p test_mentor.py` | All 8 passed. |

The Python results include unavailable isolation, missing executables and
encoding errors. Many tests check each lesson separately. The totals count
subtests and do not represent independent defects.

The combined command covers the platform suite in `tests/`. Both the Node
cart simulation and the 600-workload scheduling comparison passed. All 13
render scripts for parts 18–30 expected Go to be marked as expanding.
TypeScript verification requires a missing `tsc`. The Bash project returned
`Unavailable`. The command skipped 46 browser scripts because Playwright was
absent. To include them, install Playwright and its Chromium browser in the
test environment. Existing opt-in runtime checks retain their own flags.

The independent practice folders are outside the platform suite. Running
`py -3.13 -B` on each `local-*-lab/test.py` separately passed applied AI,
data science and machine learning. Deep learning could not import NumPy.

## Remaining verification

No usable Linux distribution or container runtime was available here.
On Linux, run `python3 tools/diagnose.py` and
`python3 -m unittest discover -s tests` against the import, then
`python3 tests/run_all.py` against Phase 1. Record sandbox readiness and
toolchains alongside results. The GitHub Actions workflow has not run.
Both jobs retain failures. They do not install Playwright.
