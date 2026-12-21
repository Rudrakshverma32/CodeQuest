"""Run trusted, unmodified course references. Never pass learner code here."""
import argparse
from collections import defaultdict
from contextlib import nullcontext
import json
from pathlib import Path
import sys
import threading
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.jobs import EXERCISES, normalize
from engine.runner import readiness, run


def check(item):
    ident, exercise = item
    lang = exercise.get('runtime', exercise['language'])
    outputs = []
    cancel = threading.Event()
    cancel.grading = True
    for index, case in enumerate(exercise['tests']):
        response = run(lang, exercise['solution'], case['input'], cancel)
        actual = normalize(response['stdout'])
        if response['status'] != 'OK' or actual != normalize(case['expected']):
            print('FAIL', lang, ident, index, response['status'],
                  ascii(response['stderr'][:180]), ascii(actual[:130]), flush=True)
            outputs.append(None)
        else:
            outputs.append(actual)
    return ident, outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--trusted-references', action='store_true', required=True,
                        help='I trust this checkout and authorize running its sample solutions.')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--compare', type=Path)
    parser.add_argument('--languages', nargs='+')
    args = parser.parse_args()
    info = readiness()
    if not info['ready']:
        parser.error(info['detail'])
    groups = defaultdict(list)
    for ident, exercise in EXERCISES.items():
        lang = exercise.get('runtime', exercise['language'])
        if not exercise.get('study_only') and len(groups[lang]) < 20:
            groups[lang].append((ident, exercise))
    previous = json.loads(args.compare.read_text(encoding='utf-8')) if args.compare else None
    report = {'platform': sys.platform, 'outputs': {}}
    if previous and previous['platform'] == sys.platform:
        parser.error('Compare with a report from the other platform.')
    available = {**info['languages'], 'science': info.get('science', {}).get('ready', False)}
    failed = False
    # The patch lives only in this standalone test process. No server is started.
    review = (patch('engine.runner_windows.approve', return_value=None)
              if sys.platform == 'win32' else nullcontext())
    with review:
        for lang in args.languages or groups:
            if not available.get(lang):
                print('UNAVAILABLE', lang, flush=True)
                failed |= bool(args.languages or previous)
                continue
            rows = dict(map(check, groups[lang]))
            report['outputs'][lang] = rows
            cases = [v for values in rows.values() for v in values]
            passed = sum(v is not None for v in cases)
            print(lang, len(rows), 'exercises', passed, '/', len(cases), 'matched expected', flush=True)
            failed |= len(rows) != 20 or passed != len(cases)
            if previous:
                match = rows == previous['outputs'].get(lang) and None not in cases
                print(lang, 'identical' if match else 'different or missing', flush=True)
                failed |= not match
            args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    return int(failed or not report['outputs'])


if __name__ == '__main__':
    sys.exit(main())
