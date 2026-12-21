# R in Part 42

Use Debian Linux x86-64 with r-base-core 4.5.0, BLAS, LAPACK and the CodeQuest isolation prerequisites. Check R --version and restart CodeQuest. The default R home is /usr/lib/R. For a dedicated compatible R installation set CQ_R_ROOT to the trusted R home containing bin/exec/R, lib/libR.so and library/base. The runtime is a separate prerequisite. Older preview notes describe earlier releases.

Use cat for plain output and readLines(file("stdin"), n=1) for one input line. The grader starts with only base loaded. Use the supplied functions for summaries. For the standalone project run Rscript --vanilla test.R in local-r-lab.

# Dart in Part 41

Install a clean Linux x64 Dart SDK 3.14.4 with bin/dartvm, bin/snapshots/kernel-service.dart.snapshot and lib. The default directory is /usr/lib/dart. For a different installation, run `export CQ_DART_ROOT=/absolute/path/to/dart-sdk` before starting CodeQuest. Use a dedicated SDK directory containing no private files. Check `"$CQ_DART_ROOT/bin/dart" --version` for a custom prefix. The SDK is a separate prerequisite. The existing Linux isolation requirements still apply. Earlier study preview notes are historical.

For the standalone project open local-dart-lab, put the SDK bin directory on PATH and run `dart test.dart`.

# Lua in Part 40

Install Lua 5.4 on Linux with the CodeQuest isolation prerequisites. Confirm `/usr/bin/lua5.4 -v` works and restart CodeQuest. Alternatively set CQ_LUA_ROOT to a trusted installation prefix containing bin/lua5.4 compatible with the system libraries. If isolation or the binary is unavailable, grading stays disabled. Older preview notes below describe previous releases.

For the local project, open local-lua-lab and run `lua5.4 test.lua`.

# Ruby in Part 39

Use Ruby 3.3 with its standard library on a supported Linux installation. Check ruby -v and verify ruby --disable-gems works. The default runner expects ruby to resolve below /usr/bin. Restart CodeQuest after installing the interpreter. The runtime probe checks that an isolated Ruby program can execute.

An optional CQ_RUBY_ROOT setting supports a dedicated Debian x86-64 installation prefix containing bin/ruby3.3, lib/ruby/3.3.0, lib/x86_64-linux-gnu/ruby/3.3.0 and lib/x86_64-linux-gnu/libruby-3.3.so.3.3. This release tested that layout. No interpreter binaries are bundled. The local project instructions are in local-ruby-lab/README.md.

# PHP in Part 38

Use PHP CLI 8.2 or later on a Linux installation with CodeQuest isolation. Check php -v and php -n -v. The standard adapter expects php to resolve below /usr/bin. Restart CodeQuest after installation so the readiness probe can check PHP.

A separate trusted PHP 8.4 installation can use CQ_PHP_ROOT pointing to a dedicated prefix containing bin/php8.4. This release tested that layout using the Debian x86-64 CLI and lib/x86_64-linux-gnu/libargon2.so.1. The interpreter is not bundled. See local-php-lab/README.md for the separate browser project.

# Kotlin execution in Part 37

Install JDK 21 under /usr and a complete Kotlin/JVM 1.9.24 command-line distribution. Verify java -version and kotlinc -version. Put java and kotlinc on PATH or set CQ_KOTLIN_LIB to the absolute lib directory of the trusted Kotlin distribution. Restart CodeQuest. The runtime smoke test checks that compilation and execution both work inside Linux isolation.

The adapter uses kotlin-compiler.jar, kotlin-stdlib.jar, trove4j.jar and supporting JARs from that dedicated directory. It targets JVM 17 bytecode with Kotlin standard library access. Keep the top-level main function in the default package. The single-file lab launches MainKt. No JDK or Kotlin binaries are bundled. If the smoke test fails, verify the supported Linux namespace and seccomp requirements before grading.

# C# execution in Part 36

Install a compatible Mono runtime with mono-sgen, mcs and the core assemblies. The tested Debian build was Mono 6.12 on Linux x86-64. Check mono --version and mcs --version. Restart CodeQuest after installation. Runtime readiness requires a successful isolated compile and run.

The default prefix is /usr. A trusted dedicated Mono installation can be selected by setting CQ_MONO_ROOT to the absolute prefix containing bin/mono-sgen, lib/libmono-native.so and lib/mono/4.5 with mcs.exe, mscorlib.dll, System.dll and System.Core.dll. The sandbox needs user, PID, mount and network namespaces, libseccomp and a kernel supporting a private read-only proc mount with subset=pid. The compiler targets C# 7.2. CodeQuest does not download or bundle Mono.

# Rust execution in Part 35

Install rustc, its standard library and GCC on a supported Linux system with working CodeQuest isolation. Debian packages include rustc, libstd-rust-dev and build-essential. Check rustc --version and gcc --version. Restart CodeQuest after setup. The readiness probe must compile and execute a small program before the controls are enabled.

The default expects /usr/bin/rustc, /usr/lib/rustlib and /usr/bin/gcc. For a separate trusted toolchain, launch with CQ_RUST_ROOT set to its absolute installation prefix containing bin/rustc and lib/rustlib. Use a dedicated compiler directory. A rustup proxy is not a compiler installation prefix. Part 35 used an extracted Debian Rust 1.85.1 installation. No toolchain binaries are bundled.

# Additional language setup (Part 11)

The new labs are **single-file**, offline after installation. The server never installs packages or downloads dependencies on a learner's behalf. Native Windows and WSL2 have not been acceptance-tested; use the existing Linux/WSL setup instructions, then run the local diagnostics. Execution remains disabled if namespace isolation fails.

## Executable additions

| Language | Required local tools | Tested build tools |
|---|---|---|
| TypeScript | Node.js and a standard TypeScript installation with `tsc` on PATH; compiler package must contain `lib/tsc.js` | Node 24.24.0, TypeScript 5.9.3 |
| Go | Go below `/usr/` or a dedicated trusted SDK with `GOROOT` set and its `bin` first on PATH | Go 1.23.2 |
| PHP | CLI PHP executable resolving below `/usr/bin/` | PHP 8.4.24 |
| Ruby | Ruby executable resolving below `/usr/bin/` | Ruby 3.3.8 |

On a compatible Debian/Ubuntu Linux installation, typical initial setup commands are:

```sh
sudo apt update
sudo apt install golang-go php-cli ruby nodejs npm
npm install -g typescript@5.9.3
```

Use your normal account and a properly configured npm global prefix if the global installation requires privileges. These are installation examples, not commands that were tested on Windows. Some distributions ship Go in a different layout: if readiness rejects it, use a standard toolchain installed under `/usr/local/go` and ensure `/usr/local/go/bin` is on PATH. Never disable sandbox security to force a runtime to work.

After installation, restart CodeQuest and open Settings → Run connection check, or use `python3 tools/diagnose.py`. Runtime discovery is cached for each server process; restart after installing a runtime. Optional runtime failures do not imply that the original languages are broken. `--require-runner` retains the original eight-runtime acceptance check; examine the full JSON report for the additional languages.

TypeScript uses strict single-file compilation and a small declaration for `console.log` and `require`; this is not a complete Node type environment. Go uses only its local standard library, disables module downloads, cgo, telemetry and toolchain auto-downloads, and builds in an isolated temporary cache; cold compilations can be slower than other languages. Go's compile-only limits are 30 CPU seconds per process, 45 seconds wall time, 32 MiB per output file and 256 MiB temporary filesystem. Runtime execution retains the original time and output bounds. PHP runs with `-n` (no local php.ini), Ruby with `--disable-gems`. No package manager, external modules or web server is integrated into these labs.

## Study previews

R has two introductory lessons, with editable starter code, theory questions, hints, proposed solutions and flashcards. They are visibly labeled study previews. Their reference programs have not been executed, and Run/Submit are unavailable even if a local compiler exists. Installing their toolchains alone does not enable an adapter. Do not treat them as completed executable courses.

The new languages are not yet Workshop multi-file execution targets. The isolation system has not been independently audited.


## Part 16: Bash, Lua and Dart
Bash is detected at /usr/bin/bash and executes in the existing Linux sandbox. Built-ins, arithmetic and simple control flow are supported; child processes and network operations are restricted, so external pipelines and command substitution are not supported. Lua and Dart are study previews, as is R; no verified in-app execution.

## Part 22 — Java 21
The expanded course needs Java 21 or compatible later JDK behavior. On Linux install a trusted complete JDK 21 with matching java and javac; no dependencies are downloaded by CodeQuest. Where javac is absent, the adapter can use the installed modular OpenJDK compiler (java -m jdk.compiler/com.sun.tools.javac.Main) inside its original Linux sandbox. The runtime home must be under /usr. Smoke tests determine availability and failure stays closed. Workshop accepts a root Main.java (public class Main in unnamed module) and compiles bounded .java sources with annotation processing off. No external packages, Maven/Gradle invocation, networking or subprocess execution. See JAVA_EXTERNAL_PRACTICE.md. Native Windows execution remains disabled; WSL2 not verified.

**Inherited JavaScript compatibility note:** the current test machine's Node 24.24.0 rejects the existing sandbox flag --no-expose-wasm. The same error occurs in Part 21. No flag has been weakened or removed in Part 22; the JavaScript readiness smoke test disables that runtime when incompatible.

## Part 26 Workshop

Verify node --version and tsc --version in the environment running the server. Restart CodeQuest after changing PATH. TypeScript labs are single-file. Workshop compiles the root main.ts file and its local imports with strict ES2020 CommonJS options. It ignores project configuration, uses no package downloads and runs the emitted program only after successful compilation. The exported project includes tsconfig.json for local builds with tsc -p . and a README with test steps.
