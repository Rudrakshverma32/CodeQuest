# Current limitations

## Running code

- **Native Windows execution runs with your account's permissions.** Programs can access your files and network. Only approve code you trust. Job Objects limit resources and help stop child processes. Keep the default study mode for unfamiliar code.
- **Linux execution needs working user, mount, network and PID namespaces, chroot and seccomp.** The runner stops if isolation setup fails. The kernel, compiler and local runtime directories are trusted. Read-only runtime files can be visible to programs. This single-user app has no independent security audit or dedicated virtual machine. Keep it on loopback.
- WSL2 uses the Linux runner. Local kernel policy and distribution packages determine availability. Windows smoke results do not establish Linux or WSL compatibility.
- The application works offline with the required tools present. Portable SDKs in `runtimes/` are local to a configured copy and excluded from Git. A source checkout alone cannot execute every language. Check **Settings → Run connection check** and [Windows setup](WINDOWS_SETUP.md).
- Linux restricts network access, process creation and filesystem writes. Some runtimes require same-process threads. Threaded runtimes have a virtual address-space ceiling. Resource limits vary by platform and task. A clear allocation diagnostic triggers memory feedback. An unexplained crash may remain a generic runtime error.

## Courses and grading

All 28 core paths are complete within the [published course scopes](COURSE_COMPLETION_ROADMAP.md). Completion describes curriculum coverage. Individual progress depends on solved exercises. Rust, C#, Kotlin and R have executable exercises, subject to runtime availability.

- Coding Lab checks fixed test cases and selected implementation requirements. Passing cannot prove correctness for every input. Reference answers and hidden cases are stored locally.
- SQL uses local SQLite datasets. HTML and CSS checks cover the taught structural subset. Web Studio renders a restricted static preview without JavaScript, remote assets or full browser interaction. Use the course practice guides for external projects.
- Linux Bash lessons focus on built-ins. Scientific exercises require compatible [local packages](SCIENCE_SETUP.md). The courses use small CPU datasets and simulations. GPU workloads, large model training and production deployment require separate tools.
- Workshop runs selected entry files in Python, C, C++, JavaScript, TypeScript, Java and Bash. It supports up to 32 text files and 96,000 source bytes per project. Package installation and general build systems are outside the Workshop.
- Pixel Mentor uses local rules and retrieval. Its advice can be incomplete. Optional local model inference depends on a separately configured service.

## Progress and recovery

- Coding Lab saves on Save, Run or Submit. Workshop auto-saves after a pause. Save pending changes before closing the browser. Custom input is temporary. The queue holds up to 16 waiting jobs and stops when the server exits.
- SQLite stores progress, reviews and projects locally. Automatic backups keep five database snapshots. Browser preferences and the Web Studio draft live in browser storage for the exact address and port. Export a JSON profile to include the web draft.
- Import replaces the profile after confirmation and accepts files up to 256 MiB. Close other tabs first. Keep a separate backup before restoring. Browser storage and SQLite are separate, so an interrupted restore may require re-importing the web draft.
- Adventure activity counts first completions using the server's local date. Repeated practice does not increase that day's completion count.

Earlier release limitations are preserved in the [changelog](CHANGELOG.md).
