"""python3 -m nick check FILE [--release]                 diagnostics
python3 -m nick build FILE [--release] [-o ARTIFACT]  instruction stream as JSON
python3 -m nick run ARTIFACT FUNCTION INPUT           runs an instruction stream; INPUT is JSON, a duration is {"count": 5, "unit": "ms"}
python3 -m nick print FILE                            the canonical text of a checked program
python3 -m nick session                               one JSON request per line, one JSON reply per line; the first reply names the session"""
import argparse
import json
import sys

from nick.compiler import compile_source
from nick.help import advise
from nick.printer import print_graph
from nick.runner import run
from nick.session import Session


def show(x):
    print(json.dumps(x, ensure_ascii=True), flush=True)


def session():
    s = Session()
    show({'session': s.id, 'base': 0, 'commands': sorted(s.HANDLERS)})
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            q = json.loads(line)
            reply = s.request(**q)
        except (ValueError, TypeError, KeyError, AttributeError) as e:
            reply = {'session': s.id, 'status': 'rejected', 'code': 'BAD_REQUEST', 'detail': repr(e)}
        show(reply)
    return 0


def main():
    p = argparse.ArgumentParser(prog='nick', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    c = p.add_subparsers(dest='c', required=True)
    for n in ('check', 'build', 'print'):
        q = c.add_parser(n)
        q.add_argument('file')
        q.add_argument('--release', action='store_true')
        if n == 'build':
            q.add_argument('-o', '--output')
    q = c.add_parser('run')
    for n in ('artifact', 'function', 'input'):
        q.add_argument(n)
    c.add_parser('session')
    a = p.parse_args()
    if a.c == 'session':
        return session()
    if a.c == 'run':
        with open(a.artifact, encoding='utf-8') as f:
            r = run(json.load(f), a.function, json.loads(a.input))
        show(r)
        return 0 if r['status'] == 'ok' else 1
    with open(a.file, 'rb') as f:
        try:
            source = f.read().decode('utf-8')
        except UnicodeDecodeError as e:
            show({'ok': False, 'diagnostics': [{'code': 'UNSUPPORTED_SYNTAX', 'target': 'module', 'span': [e.start, e.end], 'expected': 'UTF-8 text', 'actual': 'other bytes'}]})
            return 1
    r = compile_source(source, 'release' if a.release else 'development')
    if not r['ok']:
        show({'ok': False, 'diagnostics': [{**d, 'help': advise(d, source)} for d in r['diagnostics']]})
        return 1
    if a.c == 'print':
        print(print_graph(r['graph']), end='')
    elif a.c == 'check':
        show({'ok': True, 'mode': r['mode']})
    elif a.output:
        with open(a.output, 'w', encoding='utf-8') as f:
            json.dump(r['artifact'], f)
    else:
        show(r['artifact'])
    return 0


sys.exit(main())
