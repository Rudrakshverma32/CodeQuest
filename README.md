# CodeQuest

CodeQuest is an offline learning app with guided courses, coding exercises, revision cards and a multi-file Workshop. It serves the interface on your own computer and stores progress in SQLite. See the [course roadmap](COURSE_COMPLETION_ROADMAP.md), [content inventory](CONTENT_MANIFEST.json) and [release history](CHANGELOG.md).

## Start learning

Extract the complete folder somewhere writable. Use Python 3.10 or later. The server uses the Python standard library, and the browser assets are local. Open the address printed by the launcher. Press Ctrl+C in the console to stop the server.

| Platform | From the CodeQuest folder |
| --- | --- |
| Windows 10 or 11 | Double-click **START CODEQUEST.bat**. Run **diagnose-windows.bat** if startup fails. |
| Linux | Run `python3 app.py --no-browser`. See [language setup](LANGUAGE_SETUP.md) for the isolation and runtime requirements. |
| WSL2 | With a Linux distribution already configured, run `.\start-wsl.bat` from PowerShell or run the Linux command inside the distribution. |

**Windows execution is off by default.** For programs you trust, launch `.\start.bat --trusted` from PowerShell and review the desktop prompt. Programs run with your account's file and network access. See [Windows setup](WINDOWS_SETUP.md) and [current limitations](KNOWN_LIMITATIONS.md).

To move your progress, save your work and choose **Settings → Export progress**. Import replaces existing progress after confirmation. Keep the original folder until you verify the restored data.

## Verify a checkout

Run commands from the project root. On Windows use `py -3.13` in place of `python3` if that is your Python launcher.

- Windows smoke tests — `py -3.13 -B -X utf8 tests/run_all.py --windows-smoke`. These execute trusted test programs with simulated approval.
- Full suite on a compatible Linux host — `python3 -B -X utf8 tests/run_all.py`. Requires Node.js and the course toolchains. Browser checks need Playwright and a browser.
- Local diagnostics — `python3 tools/diagnose.py`.
- Verify the inventory — `python3 tools/build_manifest.py --check`. After editing course content or the [release version](engine/version.py), run `python3 tools/build_manifest.py` to regenerate it.
