# Phase 7 and final Windows verification

Test host was Windows 11 build 22631 with Python 3.13.2. The checkout contains local runtime packages. No system language installation or permanent PATH change was made in this phase.

## Where to start

- [README](README.md) covers Windows, Linux, WSL2 and test commands.
- [Current limitations](KNOWN_LIMITATIONS.md) and the [roadmap](COURSE_COMPLETION_ROADMAP.md) distinguish course coverage from learner progress.
- [Changelog](CHANGELOG.md) indexes the archived reports. Git identified 308 unchanged moves to [docs/history](docs/history). The original manifest and earlier development notes are preserved there.
- [Release identifier](engine/version.py) supplies health, bootstrap and the generated [manifest](CONTENT_MANIFEST.json). The sidebar and Settings use bootstrap. The inventory records current counts. Historical verification claims stay in the archive.

## Results

| Check | Outcome |
| --- | --- |
| Windows baseline | 39 passed, 2 Linux tests skipped |
| Final Windows smoke suite | 27 passed and 2 Linux skips in the first group, then 29 passed |
| Python regression selection | 78 passed |
| Node and browser tests | All 16 scripts exited 0, including Chrome desktop and 360px checks |
| Native reference samples | 47 cases passed across 19 languages and scientific Python |
| Operating systems model comparison | 600 workloads passed |
| Bash project | Custom data, unfinished exercise and completed check passed |
| TypeScript | 300 modules compiled in strict mode. All 509 cases passed on the full rerun |
| Diagnostics | Exit 0. HTTP, local assets, bootstrap and database write/read-back passed |
| Manifest | 28 courses, 1,674 lessons, 1,674 coding exercises, 5,705 coding cases and 1,674 revision cards |

The copied-install test initially failed because a root-level version file was missing from the copy. Moving it into the packaged engine fixed startup. The first TypeScript pass timed out on four cases while several tests ran concurrently. The Windows reference harness now runs two Node workers instead of four. Runner deadlines and resource limits stayed unchanged.

## Reproduction

Run the following from the project root in PowerShell. The smoke command ran before and after the changes. The generator's check also ran after the final manifest refresh.

```powershell
py -3.13 -B -X utf8 tests/run_all.py --windows-smoke
py -3.13 -B -X utf8 tools/build_manifest.py
py -3.13 -B -X utf8 tools/build_manifest.py --check
py -3.13 -B -X utf8 -m unittest discover -s tests -p test_manifest.py
py -3.13 -B -X utf8 -m unittest discover -s tests -k '*.test_content' -k '*.test_curriculum' -k '*.test_progress' -k '*.test_structure' -k 'test_revision.' -k 'test_learning.' -k 'test_mentor.' -k '*.test_elite' -k '*.test_roadmap_references' -k 'test_phase5.' -k 'test_core.Core.test_notes' -k 'test_core.Core.test_bad_input' -k 'test_core.Core.test_hints'
py -3.13 -B tools/diagnose.py
py -3.13 -B -X utf8 tests/part30_compare.py
```

The [Phase 5 test commands](PHASE5.md) describe the JavaScript loop, including the temporary Workshop project. The Chrome script now also compares the health endpoint, manifest, sidebar and Settings.

For the native samples I used only fixed course references and simulated desktop approval in the standalone test process. The following commands reproduce those checks on a trusted copy. Use a separate PowerShell session and close it afterwards.

```powershell
$env:CQ_WINDOWS_RUNNER='1'; @'
from tools.compare_runners import check, EXERCISES, patch
samples={}
for key,e in EXERCISES.items():
    samples.setdefault(e.get('runtime',e['language']),(key,e))
with patch('engine.runner_windows.approve', return_value=None):
    for lang, item in samples.items():
        key, outputs = check(item)
        print(lang,key,len(outputs),str(outputs)[:88],flush=True)
'@ | py -3.13 -B -X utf8 -

$env:CQ_WINDOWS_RUNNER='1'; @'
from unittest.mock import patch
import runpy
with patch("engine.runner_windows.approve",return_value=None):
    runpy.run_path("tests/part33_project.py")
    runpy.run_path("tests/part26_references.py")
'@ | py -3.13 -B -X utf8 -
```

## Remaining limits and manual checks

No usable WSL distribution was present. Real Linux filesystem, syscall and allocation checks remain unverified here. See [Phase 6](PHASE6.md). The Windows runs sampled the course bank. They did not grade every solution against all 5,705 cases, run every historical Python browser script, or test a clean Windows 10 installation. Native execution still uses the current account's permissions.

1. Launch **START CODEQUEST.bat** in the working folder. Verify that your usual profile and progress appear at the expected browser address.
2. Save a draft and export progress in Settings. Keep the downloaded file separate from the application folder. Avoid importing over the live profile during a rehearsal.
3. For trusted programs only, start `.\start.bat --trusted` and verify the desktop prompt. Decline one run and confirm that the program stays stopped.
4. Keep the local `runtimes/` folder with the application when moving it. A Git checkout does not include those SDKs.
