# Phase 5 verification

Windows 11 build 22631, Python 3.13.2, Node and headless Chromium via Playwright. Tests used temporary profiles.

## Commands and results

- Before editing, `py -3.13 -B -X utf8 tests/run_all.py --windows-smoke` passed 19 Windows and 14 integration tests. `py -3.13 -B -X utf8 -m unittest discover -s tests -p test_learning.py` passed 10 tests.
- After editing, `py -3.13 -B -X utf8 tests/run_all.py --windows-smoke` passed 19 Windows and 15 integration tests, including a running Python Workshop project cancelled on Windows. The suite uses fixed programs and simulated desktop approval in the test process.
- After a compiler cleanup failure, the runner now waits for child processes to leave the Windows Job Object. The following PowerShell check passed 10 out of 10 runs.

```powershell
$env:PYTHONPATH='tests'
$cases=@('test_runner_windows.WindowsExecution.test_cancel_compiler_tree')*10
py -3.13 -B -m unittest @cases
```

- This regression selection printed `Ran 75 tests` and `OK`.

```powershell
py -3.13 -B -X utf8 -m unittest discover -s tests -k '*.test_content' -k '*.test_curriculum' -k '*.test_progress' -k '*.test_structure' -k 'test_revision.' -k 'test_learning.' -k 'test_mentor.' -k '*.test_elite' -k '*.test_roadmap_references' -k 'test_phase5.'
```

- All 16 JavaScript scripts exited 0. The browser test exercised Ctrl+Enter, search, Tab navigation, a SQL run, Web Studio preview, Workshop cancellation and queued Lab cancellation, saving and reloading, export, dismissed and confirmed import, and revision features. It checked mobile and desktop layouts at 360 and 1366 pixels, loaded all 19 language modes and monitored for external HTTP requests. A simulated slow Workshop process made browser cancellation reproducible.

```powershell
$env:NODE_PATH="$HOME\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules"
@'
from engine.workshop import TEMPLATES
import tempfile, sys, subprocess
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    for name,src in TEMPLATES["js-threadly"].items():
        (Path(tmp)/name).write_text(src,encoding="utf-8")
    for path in sorted(Path("tests").glob("*_test.js")):
        args={"part25_cart_test.js":[tmp],"revision_browser_test.js":[sys.executable]}.get(path.name,[])
        subprocess.run(["node",str(path),*args],check=True)
'@ | py -3.13 -B -X utf8 -
```

- `py -3.13 -B tools/diagnose.py` exited 0. Loopback HTTP, assets, bootstrap and persistence passed. Native execution was off by default.

## Coverage limits and optional manual checks

This run excluded Linux isolation tests, the full historical Python browser suite and exhaustive grading of every course solution. No manual screen reader or visual contrast audit was performed.

1. Launch CodeQuest and check editor focus and theme with your normal Windows accessibility settings. Try Ctrl+F and Tab.
2. For trusted code only, use the trusted Windows launcher, review the desktop prompt and try Stop while a project runs.
3. Save your work and export from Settings. Use a disposable profile for a restore rehearsal because confirmation replaces progress. Verify your notes, project versions, reviews and Web Studio draft.
