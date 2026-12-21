# Phase 6 verification

Windows 11 build 22631, Python 3.13.2. Tests used disposable profiles.

## Changes and scope

- The Linux worker now keeps the private root read-only and gives `/work` a separate writable mount on the same quota-limited filesystem. `/tmp` still aliases `/work`. The worker checks both mount flags before continuing. See the [mount manual on read-only bind mounts](https://man7.org/linux/man-pages/man8/mount.8.html).
- Reviewed namespace launch, capability removal, runtime syscall rules, compiler exceptions, read-only runtime directories and resource limits. The existing compiler and same-process thread exceptions remain. This review does not establish isolation for hostile code. Native Windows execution still requires trusted programs.
- Runtime allocation diagnostics and Windows memory failure codes receive a clear message with the original diagnostic under the output cap. Programs can emit arbitrary text, so diagnostic matching is approximate. An unexplained kill or crash alone cannot establish memory exhaustion.
- Host must occur once and match a supported loopback address and port. A POST with an Origin must supply exactly one matching origin. Local clients without Origin remain supported.

## Windows results

| Command | Result |
| --- | --- |
| `py -3.13 -B -X utf8 tests/run_all.py --windows-smoke` before changes | 19 + 15 passed |
| Same command after changes | 26 run with 2 Linux skips, then 15 passed. 39 passed in total |
| `py -3.13 -B -X utf8 -m unittest discover -s tests -p test_phase6.py -v` | 5 passed and 2 skipped. Included in the smoke totals |
| `py -3.13 -B tools/diagnose.py` | Exit 0. Loopback HTTP, assets, bootstrap and write/read-back passed |

The following commands passed 75 Python tests and the Chrome browser checks. The Windows smoke suite uses fixed local fixtures and simulates approval in the test process.

```powershell
py -3.13 -B -X utf8 -m unittest discover -s tests -k '*.test_content' -k '*.test_curriculum' -k '*.test_progress' -k '*.test_structure' -k 'test_revision.' -k 'test_learning.' -k 'test_mentor.' -k '*.test_elite' -k '*.test_roadmap_references' -k 'test_phase5.'
$env:NODE_PATH="$HOME\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules"
$python=py -3.13 -c "import sys;print(sys.executable)"
node tests/revision_browser_test.js $python
```

## Remaining coverage

Windows tests exercised both loopback names, rejected malformed headers and checked a real Windows memory allocation failure. The seccomp test intercepted policy registration with test doubles. No WSL distribution was available. Run `python3 -B -m unittest discover -s tests -p test_phase6.py -v` on a Linux host with working namespaces and libseccomp to verify real network, fork, mount, ptrace and filesystem denials plus allocation failure. The exhaustive historical course suite was outside this run.

For a manual Windows check, start CodeQuest and open both loopback names using the launcher's port. Save a note from each and verify it survives reload. With trusted execution enabled, check that the desktop approval prompt still appears and that declining leaves the program unexecuted.
