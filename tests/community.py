"""Checks every function in community/: NAME.nick must pass the release check, NAME.json must test each of its functions at least twice."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from nick.compiler import compile_source
from nick.runner import run


def problems(source):
    r = compile_source(source.read_text(encoding='utf-8'), 'release')
    if not r['ok']:
        return [f"{d['code']}: {d}" for d in r['diagnostics']]
    tests = source.with_suffix('.json')
    if not tests.is_file():
        return [f'{tests.name} is missing']
    try:
        t = json.loads(tests.read_text(encoding='utf-8'))
        about, cases = t['about'], [(c['function'], c['input'], c['expected']) for c in t['cases']]
    except (ValueError, KeyError, TypeError) as e:
        return [f'{tests.name} is not in the format of CONTRIBUTING.md: {e!r}']
    bad = [] if isinstance(about, str) and about.strip() else ['"about" is empty']
    for name in r['artifact']['functions']:
        if sum(f == name for f, _, _ in cases) < 2:
            bad.append(f'{name} needs at least two cases')
    for f, value, expected in cases:
        got = run(r['artifact'], f, value)
        # An error also carries a node id ("at"), which nobody should have to guess: only the named fields count.
        if any(k not in got or json.dumps(got[k]) != json.dumps(v) for k, v in expected.items()) or 'status' not in expected or (expected['status'] == 'ok' and 'value' not in expected):
            bad.append(f'{f}({json.dumps(value)}): expected {expected}, got {got}')
    return bad


def main(folder):
    failed = 0
    for source in sorted(folder.glob('*.nick')):
        bad = problems(source)
        print(('FAIL ' if bad else 'ok   ') + source.name)
        for b in bad:
            print('     ' + b)
        failed += bool(bad)
    for tests in sorted(folder.glob('*.json')):
        if not tests.with_suffix('.nick').is_file():
            print(f'FAIL {tests.name} has no .nick file')
            failed += 1
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent/'community'))
