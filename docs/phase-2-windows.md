# Phase 2 verification on Windows 11

Python 3.13.2, SQLite 3.45.3, Tcl/Tk 8.6 and MinGW-w64 GCC/G++ were present.
The checks used disposable databases. No course IDs or SQLite schema changed.

## Launch and packaging

| Command or probe | Result |
|---|---|
| `cmd /d /c "install.bat <nul"` | Exit 0. Detected Python, SQLite, Tk, Node, GCC, G++ and Java. No javac or tsc on PATH. |
| `cmd /d /c "start.bat 65536 <nul"` | Exit 1 with a port range message. |
| `py -3.13 -B tools/diagnose.py` | Exit 0 before and after. Loopback HTTP, assets, bootstrap, write and read-back passed. |
| `py -3.13 -B -m unittest discover -s tests -p test_windows_launch.py -v` | 5 passed. Includes real batch startup from a Unicode path with spaces, live HTTP via a browser stand-in, duplicate port rejection, Windows browser fallback, concurrent SQLite writes and file release. |
| `py -3.13 -B -m unittest discover -s tests -p test_core.py -k http -k progress -k content` | 3 passed, including Host and Origin rejection checks. |
| `py -3.13 -B -m unittest discover -s tests -p test_workshop.py -k zip -k persistence` | 2 passed before and after. |
| `git ls-files --eol '*.bat' '*.ps1' '*.sh'` | CRLF on disk for all 6 batch files and 1 PowerShell script. LF for both shell scripts. |

A separate default-browser probe received an HTTP request at a unique loopback
URL. A busy default port simulated by mapping 8765 to a real occupied socket
selected a working alternate port. PowerShell parsed the WSL launcher without
errors. Linux, live WSL, Windows 10 and GitHub Actions remain unverified.

## Regression results

Before editing, the Part 14 storefront export and Part 17 content checks
reproduced Windows encoding errors. Both passed on rerun under the default
Windows encoding. All three Part 6 tests passed. All 13 Node render scripts
passed, including a separate rerun with a synthetic incomplete course.

`py -3.13 tests/run_all.py` exited 1 after 231 unittest tests in 862.196s.
There were 5,383 failures, 196 errors and 13 skips, including individual
lesson subtests. The Phase 1 counts were 5,378 failures and 207 errors.
No Unicode errors remained. Six former encoding errors now report unavailable
execution. Of the failures, 5,375 included Unavailable. The other eight
involved readiness or empty runner output.

The three remaining failed command groups were missing tsc, the isolated
Bash project and Python discovery. Playwright was absent, so 46 browser
scripts were skipped. The 196 errors break down as follows.

- 132 Java checks could not find javac.
- 60 scientific examples exited unsuccessfully. NumPy was absent.
- Two C file examples and the curriculum run failed at the file exercise.
  A separate GCC probe using tmpfile() returned Permission denied. The
  launcher does not elevate privileges or change the exercise.
- One C++ stable-sort compilation exceeded 10 seconds. Its isolated rerun
  passed alongside C atomics and HTML language examples.

## Manual acceptance

1. Run `install.bat` from a writable extracted folder. Check the reported tools.
2. Double-click `START CODEQUEST.bat`. Check that the printed loopback address
   opens and that existing progress is visible.
3. Start a second copy requesting that exact port. Confirm it explains the
   conflict. Run `start.bat 9001 --no-browser` with an unused port.
4. Save a Unicode draft, stop with Ctrl+C and restart. Check the draft.
5. Run `diagnose-windows.bat` and check the HTTP result in the JSON report.
6. On a configured WSL2 host, run `start-wsl.bat` and check the printed URL.
