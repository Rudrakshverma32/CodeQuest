"""Run from any directory with Python 3.10+, Node and the course toolchains."""
import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

TESTS = Path(__file__).resolve().parent
ROOT = TESTS.parent
sys.path.insert(0, str(ROOT))


def windows_smoke():
    """Run only known local fixtures. Never auto-approve an arbitrary test suite."""
    if sys.platform != 'win32':
        raise SystemExit('The Windows smoke suite requires a native Windows host.')
    import os
    sys.path.insert(0, str(TESTS))
    selected = {
        'test_coding': ('errors_and_limits', 'cancel_and_busy', 'judging_and_persistence',
                        'http_coding', 'hints_and_private_content'),
        'test_workshop': ('templates_real_execution', 'real_http', 'stop_project', 'persistence_versions',
                          'zip_roundtrip_and_rejection'),
        'test_adventure': ('coding_accepted_and_run_no_credit',),
        'test_part5': ('readiness', 'structural_checks', 'sql_restrictions'),
        'test_core': ('http',),
        'test_part13': ('http',),
        'test_part14': ('submission_and_http',),
        'test_part15': ('submission_and_http',),
        'test_part22': ('java_workshop_http',),
        'test_part23': ('html_workshop_http',),
        'test_part24': ('css_workshop_http',),
        'test_part25': ('js_workshop_http',),
        'test_part26': ('ts_workshop_http',),
        'test_part27': ('sql_workshop_http',),
        'test_part28': ('dbms_workshop_http',),
        'test_part29': ('backend_workshop_http',),
        'test_part30': ('os_workshop_http',),
        'test_part32': ('se_workshop_http',),
        'test_part33': ('bash_workshop_http',),
    }
    runner = unittest.TextTestRunner(verbosity=2)
    suite = unittest.TestSuite()
    for module in ('test_runner_windows', 'test_windows_launch', 'test_phase6', 'test_manifest'):
        suite.addTests(unittest.defaultTestLoader.loadTestsFromName(module))
    native = runner.run(suite)
    trusted = unittest.TestSuite()
    for module, names in selected.items():
        loader = unittest.TestLoader()
        loader.testNamePatterns = ['*.test_' + name for name in names]
        tests = loader.loadTestsFromName(module)
        if tests.countTestCases() != len(names):
            raise RuntimeError('Missing smoke tests in ' + module)
        trusted.addTests(tests)
    with patch.dict(os.environ, CQ_WINDOWS_RUNNER='1'), \
            patch('engine.runner_windows.approve', return_value=None):
        legacy = runner.run(trusted)
    return int(not (native.wasSuccessful() and legacy.wasSuccessful()))


def main():
    if sys.argv[1:] == ['--windows-smoke']:
        return windows_smoke()
    failures = []

    def run(*command):
        print("\n>", *command, flush=True)
        try:
            subprocess.run(command, cwd=ROOT, check=True)
        except (OSError, subprocess.CalledProcessError) as error:
            print("FAIL", error, flush=True)
            failures.append(command)

    python = (sys.executable, "-B", "-X", "utf8")
    node = shutil.which("node")
    if not node:
        print("FAIL Node.js is required for JavaScript regressions.")
        failures.append(("node",))

    with tempfile.TemporaryDirectory() as folder:
        from engine.workshop import TEMPLATES

        for name, source in TEMPLATES["js-threadly"].items():
            (Path(folder) / name).write_text(source, encoding="utf-8")

        if node:
            for script in sorted(TESTS.glob("*_test.js")):
                args = [folder] if script.name == "part25_cart_test.js" else []
                if script.name == "revision_browser_test.js":
                    args = [sys.executable]
                run(node, script, *args)

        browsers = sorted(TESTS.glob("*browser*.py"))
        if importlib.util.find_spec("playwright") is None:
            print(f"SKIP {len(browsers)} browser scripts (Playwright is not installed).")
        else:
            for script in browsers:
                args = [folder] if script.name == "part25_cart_browser.py" else []
                run(*python, script, *args)

    if sys.platform == "win32":
        from engine.runner_windows import jscompiler
        compiler = jscompiler()
    else:
        compiler = shutil.which("tsc")
    if not compiler:
        print("FAIL part26_references.py requires the TypeScript compiler (tsc).")
        failures.append(("tsc",))
    else:
        run(*python, TESTS / "part26_references.py")
    for name in ("part30_compare.py", "part33_project.py"):
        run(*python, TESTS / name)
    run(*python, "-m", "unittest", "discover", "-s", "tests")
    print(f"\n{len(failures)} failed commands")
    for command in failures:
        print("FAIL", *command)
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
