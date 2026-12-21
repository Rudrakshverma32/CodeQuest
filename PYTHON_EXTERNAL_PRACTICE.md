# Python: beyond the isolated core path

These are optional exercises to go beyond the tested core curriculum. They are intended for an ordinary trusted local Python 3 environment, **not** the CodeQuest runner. Review the code before running it. The sandbox blocks networking, process creation and some thread primitives; a real asyncio event loop also failed because socketpair creation was denied. Never weaken sandbox security to run these examples. External environment setup and exercises below have not been fully execution-tested in this release.

## 1. Reproducible environment
Create a new folder and a virtual environment using `python -m venv .venv`. Activate it with `.venv/bin/activate` on a POSIX shell or `.venv\Scripts\activate.bat` in Windows Command Prompt. If activation is unavailable, invoke the environment's Python executable directly. Write a small standalone module and put tests into a separate file, e.g. `test_report.py`. Run `python -m unittest discover -v`. Use `python -m pip list` to check the environment. Add dependency declarations and pin reviewed dependencies only if your project actually uses them.

## 2. Async I/O and cancellation
Run the following trusted example externally; await both scheduled tasks. Explain why suspension is different from parallel CPU execution. Experiment with cancelling a task and handling CancelledError without swallowing unrelated exceptions.

```python
import asyncio

async def fetch_label(label, delay):
    await asyncio.sleep(delay)
    return label

async def main():
    result = await asyncio.gather(
        fetch_label("alpha", 0.02), fetch_label("beta", 0.01)
    )
    print(result)  # gather retains input order

if __name__ == "__main__":
    asyncio.run(main())
```

Extend with a deadline via asyncio.wait_for, a finally block and an assertion for both successful and cancelled tasks. Begin with synthetic delays, not network calls.

## 3. Threads and processes
Implement an increment of a shared counter guarded by threading.Lock. Start two trusted worker threads, join them, assert the expected total; explain the difference between atomic access and a compound update. Then implement a pure top-level function that squares integers, and map it through concurrent.futures.ProcessPoolExecutor (inside the main guard). Compare it with sequential map on a small dataset. Discuss process startup, serialization, scheduling, bounded work and errors; do not assume parallel execution is faster. Investigate race conditions using controlled synthetic tests only.

## 4. Packaging and static analysis
Separate a package (e.g. study_log/__init__.py, model.py, commands.py) from tests and the executable entry point. Define a pyproject.toml containing project name, version and supported Python versions, with a reviewed build backend if you intend to package. Write annotations for input/output and verify runtime contracts separately. An optional installed static checker can detect mismatched argument types; runtime unit tests must still test behavior. Add a README with setup, test commands and failure cases. Do not rely on unreviewed packages or publish credentials.

## 5. Integration and project review
Extend the Workshop study log with persistent JSON files: use a temporary sibling path, flush/close it, then replace the original only after complete validation. Test missing/truncated/malformed data, duplicate identifiers, valid empty state and simulated write failure. Record expected invariants. Compare sorted summaries across repeated runs, profile using cProfile locally, and review memory/time growth. Review a teammate's implementation or ask for an independent code review. Add a test workflow to a version-controlled repository; validate it in the target environment. Learn networking and deployment in the separate backend and networking courses. These optional exercises complement, rather than replace, the core path and are not a professional certification.
