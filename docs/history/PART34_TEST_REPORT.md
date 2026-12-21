# Part 34 · Go

## Verified on Linux

- Compiled 52 examples, 52 output questions and 52 reference solutions using standalone Go 1.24.4. All 104 displayed outputs and 181 solution cases matched after trimming surrounding whitespace. See part34-references.log.
- The local shipment module passed go test -v . and go test -race . with six table cases and twelve concurrent calls.
- The selected Python suite passed 24 checks covering curriculum, saved progress, catalog consistency, revision, runtime metadata and HTTP checks. One isolated Go test was skipped. See part34-regression.log.
- Chromium 131 over loopback HTTP passed the shipment step, process-all, custom input and reset checks at 360×800, 768×1024, 1366×768 and 1920×1080. All 28 course entry lessons and archived routes were checked. See part34-browser.log and tests/part34_browser.py.
- Packaging checks compare all earlier exercise entries and non-Go course records with v0.33. Both ZIP archives passed integrity checks.

## Limits

The Go lessons use standard packages. The shipment simulator demonstrates classification in JavaScript. It does not compile Go. The separate local module uses your Go installation. This release was tested with a standalone compiler. The isolated Go grader, Windows and WSL2 were not verified. The course covers core Go. Production deployment, advanced profiling and external dependencies are outside this scope. Independent prompts and project briefs are self-assessed.

The installed /usr/bin/go did not provide the Go compiler. A temporary Go SDK outside /usr was used for reference verification. CodeQuest correctly reported an unsupported runtime layout. Sandbox restrictions were retained. On a supported Linux installation, run `CQ_VERIFY_GO=1 python3 tests/test_part34.py` to execute the isolated checks. The temporary compiler and browser are excluded from the archives.
