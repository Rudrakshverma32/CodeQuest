# CodeQuest for Windows 10 and 11

1. Right-click the downloaded ZIP, choose **Extract All**, and open CodeQuest in a writable folder.
2. Install Python 3.10 or later from https://www.python.org/downloads/windows/ if needed. Include Tcl/Tk, the launcher and Python on PATH.
3. Run **install.bat** to check Python, SQLite, Tcl/Tk and optional tools on PATH. This check does not install or download software. Java exercises need both `java` and `javac`.
4. Double-click **START CODEQUEST.bat**. Keep the console open. The browser opens after the local server responds. If the browser stays closed, copy the address printed in the console. CodeQuest prefers port 8765 and selects a free port if it is busy.
5. Open **Settings → Run connection check** for detected tools. Missing optional languages do not prevent study.

To choose a port, run `start.bat 9001` in Command Prompt or `.\start.bat 9001` in PowerShell. Choose a number from 1024 through 65535. If that specific port is busy, the launcher stops and asks you to choose another. Add `--no-browser` to open the printed address yourself. Press Ctrl+C to stop the server.

Run **diagnose-windows.bat** for a local HTTP and database check. It writes `diagnostic-windows.json` beside the launcher. It uses a temporary database and does not run learner programs.

## Enable trusted execution for one session

**The Windows runner is off by default. It is not an isolation sandbox.** Only run code you wrote or have reviewed and trust. Native programs and compilers have your account's access to local files and the network. Never run the app as administrator. For Linux isolation, use a configured WSL2 installation and `start-wsl.bat`.

Close any existing CodeQuest server first. In the CodeQuest folder, run this in PowerShell.

```powershell
.\start.bat --trusted
```

Alternatively, set `$env:CQ_WINDOWS_RUNNER='1'` in a PowerShell session before launching. Remove it with `Remove-Item Env:CQ_WINDOWS_RUNNER` when finished. The flag only affects the launched process and is easier to use for a single session. The web page cannot enable execution.

The browser shows a warning the first time it sees trusted mode at that address. Each executable job still requires separate desktop approval. Check every file in the prompt. Escape cancels. One approval covers a submission's test cases. Python system and network import warnings are only review aids. SQL, HTML and CSS use the bundled checker without a separate Tk prompt.

Each run gets a temporary working folder, limited environment, separate 64 KiB stdout and stderr caps, a Windows Job Object and a wall timeout. The worker is suspended until assigned to its job. Setup failures stop execution. Normal runs allow one process, so child programs, shell pipelines and some language features are unavailable. Compilers may use up to 32 processes. Job limits do not prevent file access, network connections or disk consumption.

## Offline tools

This workspace has a local `runtimes` folder. Keep it with the app. Starting the server, checking readiness and running course examples do not install packages. Dependencies already present on this PC include Python, Node, MinGW, Windows .NET Framework, MSYS2 Bash and TypeScript from VS Code. The remaining SDKs and optional scientific Python packages are in `runtimes`. No system PATH change is needed.

A source-only Git clone does not contain these large binaries. On another PC, **install.bat** only checks availability. For a fresh setup, use these steps for missing tools only.

1. Get Python 3.10+ from [Python for Windows](https://www.python.org/downloads/windows/). Enable the launcher, SQLite and Tcl/Tk. For this optional scientific wheel set use 64-bit Python 3.13.
2. For JavaScript, extract the [Node.js Windows x64 ZIP](https://nodejs.org/en/download) so that `runtimes/node/node.exe` exists. For TypeScript, place the official TypeScript package under `runtimes/typescript` with `bin/tsc` intact, or use the existing VS Code or npm compiler.
3. Use an existing MSYS2 UCRT64 or MINGW64 GCC installation. For a portable setup extract a complete MinGW-w64 toolchain so `runtimes/mingw64/bin/gcc.exe` and `g++.exe` exist together with their libraries. For an optional MSYS2 installation on a different PC the UCRT64 shell command is `pacman -S --needed mingw-w64-ucrt-x86_64-gcc`. The runner also looks in `C:/msys64/ucrt64/bin` and `C:/msys64/mingw64/bin`.
4. Java needs a JDK. Extract a JDK 21 Windows x64 ZIP to `runtimes/jdk` with both `bin/javac.exe` and `bin/java.exe`, or run `py -3.13 tools/portable.py jdk`. Kotlin needs this JDK too.
5. Restart and use **Settings → Run connection check**. Detection checks files and packages. A small program confirms actual execution.

For a new Windows x64 checkout with internet access, the following explicit setup downloads optional packages into the project. It skips existing folders. Run only for missing tools. The Lua build and Rust linker need GCC. Archive extraction uses the Windows tar utility. R is unpacked without launching its installer. Keep vendor notices with the packages.

```powershell
py -3.13 tools/portable.py jdk kotlin go rustc ruby php lua dart Rscript science
```

The optional Python wheels are installed to `runtimes/science` only. `tools/windows-science.txt` pins their hashes for CPython 3.13 x64. The server itself still uses the Python standard library. A cached wheel set in `runtimes/.tmp/wheels` permits offline reinstallation of those packages.

Absolute local tool overrides include `JAVA_HOME`, `CQ_KOTLIN_LIB`, `CQ_SCIENCE_PACKAGES`, `CQ_RUST_ROOT`, `CQ_R_ROOT`, `CQ_RUBY_ROOT`, `CQ_PHP_ROOT`, `CQ_MONO_ROOT`, `CQ_DART_ROOT` and `CQ_LUA_ROOT`. Use Windows binaries and restart after changes.

## Acceptance checklist

- Launch normally. Verify that lessons open and execution is off. Close the server and launch with `--trusted`. Check the first-use warning and Settings language results.
- In Python → Variables, run `print(input().upper())` with input `hello`. Decline once, then approve your own code and check for `HELLO`. Submit the correct exercise solution and verify progress after restart.
- Run `while True: pass` and press Stop as soon as you approve it. Expect Cancelled. Run again without stopping and expect Time Limit Exceeded. Run `print('a'*70000)` and expect Output Limit Exceeded.
- Check a C compilation error, a Java program, TypeScript output, an SQL query, an HTML/CSS report and a multi-file Workshop project. Verify Unicode input and confirm that cancelling a desktop prompt runs nothing.
- Close the trusted session and launch normally again. Verify that the web page cannot opt in. For troubleshooting run `py -3.13 tests/run_all.py --windows-smoke` from a trusted checkout. The targeted suite simulates approval for fixed test code only.

## Progress and troubleshooting

Exit with Ctrl+C. Progress is stored in `data/progress.sqlite3`. Back up that folder before upgrading. Use the same browser address to keep browser-local preferences. Check `startup-error.txt` for startup errors and run `diagnose-windows.bat` for the loopback test. A busy computer can cause timeouts. Close other builds before retrying. If Job Objects cannot be configured, the runner returns Sandbox Error and does not fall back to unrestricted execution.
