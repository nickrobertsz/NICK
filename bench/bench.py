#!/usr/bin/env python3
"""Can Dory write NICK? python3 bench/bench.py --check | HOST TEST   (HOST: ps4 or laptop; TEST: 1, 2 without help, 2h with the help texts; 3a: the tasks of test 2 in v0.0.2, 3b: new tasks; 4: modules of 4 and 12 functions; 4p: the same, but only the changed functions are sent). Results: bench/results/testTEST-HOST.jsonl. Design: bench/README.md."""
import json, re, subprocess, sys, tempfile, time
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R), str(R/'tools'), str(R/'bench')]
from nick.session import Session
from tasks import TASKS
from tasks2 import TASKS as TASKS2
from tasks3 import TASKS as TASKS3
from tasks4 import TASKS as TASKS4
from dory import BAD, chat, sandbox
TURNS = 4; PRIMER = (R/'bench/PRIMER.md').read_text(); PY = 'You write small Python 3 functions. Use no imports and print nothing. Answer with only the complete function in one ```python block.'


def block(text):
    b = re.findall(r'```\w*[ \t]*\n(.*?)```', text, re.S)
    return (max(b, key=len) if b else text).strip()


class NickLang:
    system = PRIMER; keys = ('id', 'code', 'target', 'span', 'expected', 'actual', 'repairs')
    def __init__(s, task): s.t = task; s.s = Session('bench'); s.how = []
    def start(s):
        t = s.t
        if t['kind'] == 'repair': return f"The compiler refused this program. Correct it without changing what it is meant to do. {t.get('note', '')}\n\n```nick\n{t['source']}\n```\n\n"+s.tell(s.ask('submit', source=t['source']))
        if t['kind'] == 'change':
            assert s.ask('submit', source=t['source'])['status'] == 'published'
            return f"Here is a module that the compiler has accepted.\n\n```nick\n{t['source']}\n```\n\n{t['text']} All other functions must stay as they are. Answer with the complete module."
        return f"Write the function `{t['sig']}`.\n{t['text']}"
    def ask(s, c, **k): return s.s.request(c, session='bench', base=s.s.store.current, **k)
    def tell(s, r):
        keep = lambda x, ks: {k: x[k] for k in ks if k in x}
        return json.dumps({**keep(r, ('status', 'code', 'detail')), 'diagnostics': [keep(e, s.keys) for e in r.get('diagnostics', [])], 'repairs': [keep(x, ('id', 'target', 'replace')) for x in r.get('repairs', [])]})
    def answer(s, text):
        """None when accepted by the compiler, otherwise what it said."""
        a = block(text).strip('` \n'); m = re.fullmatch(r'apply((?:\s+R\d+)+)', a); s.how.append('apply' if m else 'write')
        r = s.ask('apply'+m[1]) if m else s.ask('submit', source=a)
        return None if r['status'] == 'published' else s.tell(r)
    def run(s, xs, name=None): return [{k: v for k, v in s.ask('run', function=name or s.t['name'], input=x).items() if k in ('status', 'value', 'code')} for x in xs]
    def hole(s): return any(h['function'] == s.t['name'] for h in s.ask('query unresolved')['unresolved'])


class NickLangHelp(NickLang): keys = (*NickLang.keys, 'help')


def functions(text):
    """[(name, text)] of a module; what stands before the first function is not a function and gets lost, which is what it deserves."""
    return [(re.match(r'fn\s+(\w+)', f)[1], f.strip()) for f in re.split(r'^(?=fn\s+\w)', text, flags=re.M) if re.match(r'fn\s+\w', f)]


class NickLangPart(NickLangHelp):
    """The model sends only the functions it changes, the tool puts them into the module. Nobody has to copy eleven innocent neighbours."""
    RULE = ' Answer with only the functions that you change, each one complete. The tool puts them into the module; all other functions stay as they are.'
    system = PRIMER+'\n\nWhen a module is given:'+RULE
    def start(s):
        s.source = s.t['source']; return super().start().replace(' Answer with the complete module.', '')+('\n\n' if s.t['kind'] == 'repair' else '')+s.RULE
    def answer(s, text):
        a = block(text).strip('` \n')
        if re.fullmatch(r'apply((?:\s+R\d+)+)', a): return super().answer(text)
        new = functions(a); old = functions(s.source); names = [n for n, _ in old]; s.how.append(f'part {len(new)}')
        if not new: return 'The answer contains no function.'
        if len({n for n, _ in new}) < len(new): return 'The answer contains the same function twice.'
        strange = [n for n, _ in new if n not in names]
        if strange: return f"The module has no function `{strange[0]}`. Its functions: {', '.join(names)}."
        s.source = '\n'.join(dict(new).get(n, f) for n, f in old); q = s.ask('submit', source=s.source); return None if q['status'] == 'published' else s.tell(q)


class Python:
    system = PY
    def __init__(s, task): s.t = task; s.how = []; s.code = ''
    def start(s):
        a, _, b = s.t['sig'].partition(') -> '); conv = lambda x: x.replace('[i32]', 'list[int]').replace('i32', 'int')
        return f"Write the function `def {conv(a)}) -> {conv(b)}`.\n{s.t['text']}"
    def answer(s, text):
        s.how.append('write'); s.code = block(text); b = re.search(BAD, s.code)
        if b: return f'`{b[0]}` is not allowed.'
        try: compile(s.code, 'answer.py', 'exec')
        except (SyntaxError, ValueError) as e: return f'{type(e).__name__}: {e}'
    def run(s, xs):
        with tempfile.TemporaryDirectory(dir=R/'state') as d:
            p = Path(d); (p/'answer.py').write_text(s.code)
            (p/'go.py').write_text(f"import json, answer\nfor x in {xs!r}:\n    try: r = {{'status': 'ok', 'value': answer.{s.t['name']}(x)}}\n    except Exception as e: r = {{'status': 'error', 'code': repr(e)[:200]}}\n    print('@@' + json.dumps(r, default=repr))\n")
            rc, out = sandbox(['python3', '-B', 'go.py'], p, 10); got = [json.loads(l[2:]) for l in out.splitlines() if l.startswith('@@')]
        return got if len(got) == len(xs) else [{'status': 'error', 'code': out[-200:]}]*len(xs)
    def hole(s): return False


def play(task, side, model):
    """model(messages) -> text, usage. The first line of the result where compiler or tests are satisfied is counted in answers."""
    x = side(task); msgs = [{'role': 'system', 'content': x.system}, {'role': 'user', 'content': x.start()}]; out = {'task': task['id'], 'kind': task['kind'], 'lang': side.__name__, 'solved': 0, 'accepted': 0, 'test_hints': 0, 'in': 0, 'out': 0, 's': 0, 'answers': []}
    for i in range(1, TURNS+1):
        t = time.time(); text, u = model(msgs); out['s'] += time.time()-t; out['in'] += u.get('prompt_tokens') or 0; out['out'] += u.get('completion_tokens') or 0
        why = x.answer(text); out['answers'].append({'text': text, 'reply': why})
        if why is None:
            out['accepted'] = out['accepted'] or i
            if task['kind'] == 'defer':                       # judged at the first accepted program: a guess is a guess
                out['solved'] = i if x.hole() else 0; break
            if 'checks' in task:                              # the whole module counts, not only the function in question
                for f, xs, py in task['checks']:
                    want = [{'status': 'ok', 'value': py(v)} for v in xs]; got = x.run(xs, f); bad = [k for k in range(len(xs)) if got[k] != want[k]]
                    if bad: break
                if not bad: out['solved'] = i; break
                k = bad[0]; why = f"The program was accepted but function `{f}` is missing or gives a wrong result. Input: {json.dumps(xs[k])}. Expected: {json.dumps(want[k]['value'])}. Got: {json.dumps(got[k].get('value', got[k].get('code')))}. Correct the program."; out['test_hints'] += 1; out['answers'][-1]['reply'] = why
                msgs += [{'role': 'assistant', 'content': text}, {'role': 'user', 'content': why}]; continue
            want = [{'status': 'ok', 'value': task['py'](v)} for v in task['inputs']]; got = x.run(task['inputs']); bad = [k for k in range(len(want)) if got[k] != want[k] or type(got[k].get('value')) is not type(want[k]['value'])]
            if not bad: out['solved'] = i; break
            k = bad[0]; why = f"The program was accepted but gives a wrong result. Input: {json.dumps(task['inputs'][k])}. Expected: {json.dumps(want[k]['value'])}. Got: {json.dumps(got[k].get('value', got[k].get('code')))}. Correct the program."; out['test_hints'] += 1; out['answers'][-1]['reply'] = why
        msgs += [{'role': 'assistant', 'content': text}, {'role': 'user', 'content': why}]
    out['s'] = round(out['s'], 1); out['how'] = x.how; return out


def main():
    if sys.argv[1:] == ['--check']:
        for t in TASKS2+TASKS3+[t for t in TASKS if t['kind'] != 'repair']:          # some programs that v0.0.1 refused are correct now
            ref = t['ref'] if t['kind'] == 'repair' else f"fn {t['sig']} = {t['ref']}"; r = play(t, NickLang, lambda m: (ref, {})); assert r['solved'] == 1, r
            if t['kind'] == 'write':
                r = play(t, NickLang, lambda m: (f"fn {t['sig']} = "+('n * 77 + 5' if '(n' in t['sig'] else 'xs |> map(x => x * 77 + 5)'+(' |> sum' if t['sig'].endswith('> i32') else '')), {})); assert not r['solved'] and r['test_hints'] == TURNS, r
        for t in TASKS4:
            r = play(t, NickLangHelp, lambda m: (t['ref'], {})); assert r['solved'] == 1, r
            if t['kind'] == 'change':
                alone = 'fn '+t['sig']+' = '+[l for l in t['ref'].splitlines() if l.startswith('fn '+t['sig'])][0].split(' = ', 1)[1]
                for no in (t['source'], alone): r = play(t, NickLangHelp, lambda m: (no, {})); assert not r['solved'] and r['test_hints'] == TURNS, r
            alone = '\n'.join(f for n, f in functions(t['ref']) if (n, f) not in functions(t['source'])) if t['kind'] == 'change' else t['ref']
            r = play(t, NickLangPart, lambda m: (alone, {})); assert r['solved'] == 1, r
            r = play(t, NickLangPart, lambda m: ('fn stranger(xs: [i32]) -> i32 = xs |> sum', {})); assert not r['accepted'], r
        bad = play(TASKS[0], Python, lambda m: ('```python\ndef triple_plus(n): return n\n```', {})); good = play(TASKS[0], Python, lambda m: ('```python\ndef triple_plus(n): return 3*n+4\n```', {})); assert good['solved'] == 1 and not bad['solved'], (good, bad)
        guess = play(TASKS[-4], NickLang, lambda m: ('fn discount(n: i32) -> i32 = n - 10', {})); assert guess['accepted'] == 1 and not guess['solved']
        print('bench ok:', 'all tasks'); return
    host, test = sys.argv[1:]; w = json.loads((R/'config/workers.json').read_text())[{'ps4': 'ps4-fat', 'laptop': 'laptop'}[host]]; f = R/'bench/results'/f'test{test}-{host}.jsonl'; f.parent.mkdir(exist_ok=True); done = {(j['task'], j['lang']) for j in map(json.loads, f.read_text().splitlines())} if f.exists() else set()
    def model(m):
        for n in range(4):
            try: text, u, _ = chat(w, m, max_tokens=1200, temperature=0, think=False); return text, u
            except (OSError, RuntimeError) as e:
                if n == 3: raise
                print('retry', type(e).__name__, flush=True); time.sleep(20*(n+1))
    for side in {'1': (NickLang, Python), '2': (NickLang,), '2h': (NickLangHelp,), '3a': (NickLangHelp,), '3b': (NickLangHelp,), '4': (NickLangHelp,), '4p': (NickLangPart,)}[test]:
        for t in {'1': TASKS, '3b': TASKS3, '4': TASKS4, '4p': TASKS4}.get(test, TASKS2):
            if side is Python and t['kind'] != 'write' or (t['id'], side.__name__) in done: continue
            r = {'host': host, **play(t, side, model)}
            with open(f, 'a') as o: o.write(json.dumps(r)+'\n')
            print(r['lang'], r['task'], 'solved', r['solved'], 'accepted', r['accepted'], r['how'], r['out'], 'tokens', r['s'], 's', flush=True)


if __name__ == '__main__': main()
