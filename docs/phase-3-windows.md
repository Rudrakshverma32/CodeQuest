# Phase 3 Windows runner report

Windows 11 x64, Python 3.13.2. The Windows sample now passes **1,327 of
1,327 cases** across 400 exercises. These are comparisons with the course
answers. No Linux run was available to establish cross-platform parity.

## Start here

Open PowerShell in this folder and run `.\start.bat --trusted` for one
session. Normal startup leaves execution disabled. Only run your own trusted
code. Programs can access files and the network with your Windows account.
The [setup and acceptance checklist](../WINDOWS_SETUP.md) explains the
desktop approval, Stop button, optional local SDKs and troubleshooting.

The project now contains local SDKs under `runtimes/` for Java, Kotlin,
Go, Rust, PHP, Ruby, Lua, R and Dart, plus the scientific Python packages.
This machine already had Python, Windows .NET Framework, Node.js, TypeScript
in VS Code, MSYS2 Bash and MinGW GCC/G++. All 20 entries were available
without a system installation or permanent PATH change. Git ignores the
large binaries. A fresh source checkout alone will not include them.

## What changed

- Windows uses an explicitly enabled native runner. Linux and WSL still
  select the existing isolation adapter. No schema, lesson IDs, exercise IDs
  or grading expectations changed.
- Workers start suspended and only resume after assignment to a Windows Job
  Object with process, memory, CPU and UI limits. Assignment failure stops
  execution. Closing a job kills remaining processes. Each case gets a fresh
  work directory. Both output streams are bounded to 65,536 bytes.
- The learner sees a first-use warning and per-language availability in
  Settings. The desktop prompt reviews executable code. Native execution
  does not provide filesystem or network isolation.
- Fixed CRLF output, C temporary files, C# UTF-8 console streams, compiler
  discovery and scientific package imports. Prepared Go standard libraries,
  Python bytecode and a Matplotlib font index locally. Dart compiles to a
  kernel file. Repeat cases can reuse an approved submission's compiled
  artifact within the same job.

## Verification

| Check | Observed result |
|---|---|
| Before changes, `py -3.13 -B -m unittest discover -s tests -p test_coding.py -k errors_and_limits` | 5 failures with Unavailable |
| `py -3.13 -B -X utf8 tests/run_all.py --windows-smoke` | Exit 0. 19 Windows tests passed in 98.029s, then 14 existing tests passed in 29.359s |
| `py -3.13 -B tools/diagnose.py --require-runner` with `CQ_WINDOWS_RUNNER=1` | Exit 0, HTTP passed, 20 available. Separate disabled check passed HTTP and reported 0 enabled |
| `node --check static/app.js` and `node tests/windows_warning_test.js` | Syntax, one-time warning and Settings results passed with local fixtures |
| Targeted original reference checks for java-print, c-file-errors and ds-arrays | Examples and snippets passed. Java and C also passed the curriculum helper |
| `git diff --cached --check` | Run before committing the phase |

The Windows tests used real subprocesses and disposable databases. Fixed
fixtures simulated desktop decisions. Cases included stdin, cancellation,
compiler child termination, memory pressure, wall and CPU timeouts, excessive
stdout and stderr, compilation errors, clean environment, refusal of a second
run-stage process, denied approval, HTTP grading and saved progress.

## Exercise results

The comparison tool uses the first 20 executable exercises per runtime in
catalog order. Each test input produces an actual normalized stdout value.
The [Windows output file](phase-3-windows-output.json) combines the final
results from several runs. A separate check verified every ID, case count
and output against the current content.

| Runtime | Cases passed | Runtime | Cases passed |
|---|---:|---|---:|
| Python | 63 | C | 64 |
| C++ | 61 | JavaScript | 71 |
| Java | 59 | TypeScript | 61 |
| SQL | 60 | HTML | 60 |
| CSS | 60 | C# | 69 |
| Go | 75 | Rust | 64 |
| PHP | 74 | Ruby | 72 |
| Lua | 67 | Bash | 79 |
| Kotlin | 71 | Dart | 69 |
| R | 68 | Scientific Python | 60 |

Earlier runs exposed three C# Unicode mismatches, Java and Ruby timeouts
under load, intermittent Dart timeouts and ten science startup timeouts.
All affected runtime groups were rerun successfully. Kotlin compilation
was slow. Heavy background work can still cause timeouts.

To repeat on a trusted Windows checkout, run these commands in PowerShell.
Use `--languages dart science` to restrict the run to specific runtimes.

```powershell
$env:CQ_WINDOWS_RUNNER = '1'
py -3.13 -B -X utf8 tools/compare_runners.py --trusted-references --output windows.json
Remove-Item Env:CQ_WINDOWS_RUNNER
```

On a Linux host with the required runtimes and a working sandbox, run
the following command to compare against the recorded Windows output.
Missing groups cause the comparison to fail.

```sh
python3 tools/compare_runners.py --trusted-references --compare docs/phase-3-windows-output.json --output linux.json
```

## Outstanding checks

There was no usable WSL distribution, Docker or Podman. Linux execution,
Windows 10, GitHub Actions and real Playwright interaction remain unverified.
The full historical suite was not rerun. It includes Linux isolation
assertions that native Windows execution cannot meet. The smoke command
does not bypass those assertions in the standard suite. The sample does
not establish that every exercise or every external library works.
