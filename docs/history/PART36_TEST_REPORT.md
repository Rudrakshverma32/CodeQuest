# Part 36 · C# test report

## Linux x86-64 with Mono 6.12 and mcs

- The isolated runner verified 52 examples, 52 prediction snippets and 177 coding cases. Each original fixed-output exercise has one case. Each new exercise has at least three. See part36-references.log. Reproduce with `CQ_VERIFY_CSHARP=1 python3 tests/test_part36.py` on a configured host.
- All 31 selected regression checks passed. They cover a compilation error, restricted host file access, network and subprocess operations, wrong and accepted submissions, reopened progress, curriculum structure and revision. See part36-regression.log.
- Chromium over HTTP checked the garage at widths 360, 768, 1366 and 1920. The checks include stepping, processing all commands, custom input, reset and horizontal overflow. The desktop check submitted the capstone and visited all 28 entry lessons. See part36-browser.log and tests/part36_browser.py.
- The standalone garage program passed eight reference batches.
- Packaging checks compare other courses and their exercises with v0.35, check catalog IDs and validate both ZIPs. Earlier courses received selected regression checks only.

## Limits

C# grading supports single-file console programs using Mono and mcs with C# 7.2. The toolchain is installed separately. Windows, WSL2 and other Mono builds were not tested. Modern .NET SDK projects, NuGet, graphical applications and multi-file C# Workshop projects are outside this release. The garage trace is a JavaScript teaching aid. Grading compares output. Code style, implementation choices and independent project briefs are self-assessed.
