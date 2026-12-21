# Part 37 · Kotlin verification

## Linux x86-64, JDK 21, Kotlin/JVM 1.9.24

- Compiled 156 trusted reference programs together under separate package names. Each ran on the JVM with its own input. All 52 examples, 52 prediction questions and 181 exercise cases matched. See part37-references.log. The three log labels 0, 1 and 2 denote example, prediction and solution respectively. Compiler warnings about unused generic parameters and the guarded zero divisor are included. The zero case short-circuits before division.
- The full reference run used the standalone compiler. Selected isolated tests exercised the runtime probe, standard input, invalid source, denied operations, incorrect and accepted submissions and saved progress. For an optional full isolated rerun on a configured Linux host use `CQ_VERIFY_KOTLIN=1 python3 tests/test_part37.py`.
- All 33 selected regression checks passed. See part37-regression.log. Previous courses received selected checks only.
- Chromium over local HTTP exercised stepping, custom commands, process all, reset and horizontal page width at 360, 768, 1366 and 1920 pixels. The desktop check submitted the capstone and visited all 28 course entry lessons. See part37-browser.log.
- The local project passed eight fixed batches and 25 zone-pair checks. It was compiled directly using the JVM compiler and launched with the standard library on the classpath.
- Packaging validates both ZIP archives, catalog IDs and the preservation of non-Kotlin courses and exercises from v0.36.

## Limits

Kotlin labs target single-file JVM console programs with top-level fun main() and no package declaration. The compiler, JDK and standard library are installed separately. Compilation repeats for each grading case and can take time. Windows and WSL2 were not tested. Android applications, Compose, Gradle, external libraries and a multi-file Kotlin Workshop are outside this course. The interactive transit trace uses JavaScript. Grading compares output. Code quality and independent projects need self-review.
