#!/usr/bin/env python3
"""Runs the cards with the six Dory agents: python3 tools/dory.py [CARD ...]
One thread per machine (each serves one sequence at a time); its three agents take turns. An agent gets no tools: it answers with one file,
which is scanned, tested in a bubblewrap sandbox without network and home folder, and committed only when the test passes.
A blocked card is tried again when cards/guidance/CARD.md is newer than the block. Log: state/log.jsonl, answers: state/CARD/."""
import json, os, re, shutil, ssl, subprocess, sys, tempfile, threading, time, urllib.request
from pathlib import Path
R = Path(__file__).resolve().parents[1]; S = R/'state'; S.mkdir(exist_ok=True); LOCK = threading.Lock(); TRIES = 5
ROLE = {'ps4-1': 'lexer, parser and recovery', 'ps4-2': 'names, types, units, shadowing and holes', 'ps4-3': 'reference execution and checked arithmetic',
        'laptop-1': 'typed graph, snapshots and projections', 'laptop-2': 'lowering and integration', 'laptop-3': 'repairs, evidence and build gates'}
BAD = r'\b(subprocess|socket|ctypes|shutil|urllib|multiprocessing|importlib|pathlib)\b|\bimport os\b|(?<![.\w])(eval|exec|compile|open|__import__)\s*\('
def log(**k):
    k = {'at': time.strftime('%F %T'), **k}
    with LOCK, open(S/'log.jsonl', 'a') as f: f.write(json.dumps(k)+'\n')
    print(json.dumps(k)[:330], flush=True)
class Card:
    def __init__(s, f):
        s.id = f.stem; m = re.match(r'---\n(.*?)\n---\n(.*)', f.read_text(), re.S); s.meta = dict((l.split(':', 1)[0], l.split(':', 1)[1].strip()) for l in m[1].splitlines()); s.body = m[2].strip()
        s.agent, s.target, s.test = (s.meta[k] for k in ('agent', 'target', 'test')); s.needs = [x.strip() for x in s.meta['needs'].split(',') if x.strip()]; s.dir = S/s.id; s.dir.mkdir(exist_ok=True); s.guide = R/'cards/guidance'/f'{s.id}.md'; s.sf = s.dir/'state.json'
    @property
    def st(s): return json.loads(s.sf.read_text()) if s.sf.exists() else {'status': 'open', 'attempts': 0, 't': 0}
    def save(s, **k): j = json.dumps({**s.st, **k, 't': time.time()}); t = s.dir/'state.tmp'; t.write_text(j); t.replace(s.sf)      # atomic: the other thread reads it
    def open_(s): x = s.st; return x['status'] in ('open', 'working') or (x['status'] == 'blocked' and s.guide.exists() and s.guide.stat().st_mtime > x['t'])
def sandbox(argv, d, t):
    a = ['bwrap', '--unshare-all', '--die-with-parent', '--new-session', '--clearenv', '--cap-drop', 'ALL', '--ro-bind', '/usr', '/usr', '--symlink', 'usr/bin', '/bin', '--symlink', 'usr/lib64', '/lib64', '--symlink', 'usr/lib', '/lib', '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp', '--bind', str(d), str(d), '--chdir', str(d), '--setenv', 'PATH', '/usr/bin', '--setenv', 'PYTHONPATH', f'{d}:{d}/tests/cards', '--setenv', 'LANG', 'C.UTF-8']
    try: r = subprocess.run(['prlimit', f'--as={2<<30}', f'--cpu={t}', *a, *argv], capture_output=True, text=True, timeout=t+5, errors='replace'); return r.returncode, (r.stdout[-800:]+r.stderr[-2200:]).strip()
    except subprocess.TimeoutExpired: return 1, 'The test did not end in time: endless loop.'
def check(c, code):
    b = re.search(BAD, re.sub(r'#.*', '', code))
    if b: return f'Refused before running: `{b[0]}` is not allowed here.'
    with tempfile.TemporaryDirectory(dir=S) as d:
        d = Path(d); shutil.copytree(R/'nick', d/'nick', ignore=shutil.ignore_patterns('__pycache__')); shutil.copytree(R/'tests/cards', d/'tests/cards', ignore=shutil.ignore_patterns('__pycache__')); (d/c.target).write_text(code)
        rc, out = sandbox(['python3', '-B', c.test], d, 60); return '' if rc == 0 else 'The test failed:\n'+(out or f'exit code {rc}').replace(str(d)+'/', '')
def chat(w, msgs, **k):
    h = {'Content-Type': 'application/json'}; ctx = None
    if w.get('token_file'): h['Authorization'] = 'Bearer '+Path(os.path.expanduser(w['token_file'])).read_text().strip()
    if w['url'].startswith('https'): ctx = ssl.create_default_context(cafile=os.path.expanduser(w['ca']))
    think = k.pop('think'); b = {'model': w['model'], 'messages': msgs, 'stream': True, 'stream_options': {'include_usage': True}, 'chat_template_kwargs': {'enable_thinking': think}, **k}
    if think: b |= {'think': True, 'reasoning_effort': 'medium', 'reasoning_budget_tokens': 1024}
    text = []; usage = {}; why = None
    with urllib.request.urlopen(urllib.request.Request(w['url']+'/chat/completions', json.dumps(b).encode(), h), timeout=1200, context=ctx) as r:
        for l in r:
            if not l.startswith(b'data:') or l[5:].strip() == b'[DONE]': continue
            j = json.loads(l[5:]); usage = j.get('usage') or usage
            if j.get('error'): raise RuntimeError(str(j['error'])[:300])
            for x in j.get('choices') or []: text.append((x.get('delta') or {}).get('content') or ''); why = x.get('finish_reason') or why
    return ''.join(text), usage, why
def work(c, w, name):
    guide = c.guide.read_text() if c.guide.exists() else ''; deps = ''.join(f'\n\nFile nick/{n}.py:\n```python\n{(R/f"nick/{n}.py").read_text()}\n```' for n in ('model',)); old = R/c.target
    base = [{'role': 'system', 'content': (R/'docs/INTERFACES.md').read_text()+deps}, {'role': 'user', 'content': f'You are Dory agent {c.agent}, responsible for {ROLE[c.agent]}. Write the Python 3.12 module {c.target}, standard library only, no prints, no code that runs on import, short plain code, few comments. Never write code for one example of the test. Return ONLY the complete module in one ```python block.\n\n{c.body}\n\nThis test must pass:\n```python\n{(R/c.test).read_text()}\n```'+(f'\n\nAdvice of the coordinator:\n{guide}' if guide else '')}]
    msgs = base; last = ''; same = 0; k = c.st['attempts']; t0 = time.time(); written = c.st.get('written', 0)
    prev = sorted(c.dir.glob('answer*.py'), key=lambda p: p.stat().st_mtime) if guide else []
    if prev: code = prev[-1].read_text(); why = check(c, code); msgs = base+[{'role': 'assistant', 'content': f'```python\n{code}\n```'}, {'role': 'user', 'content': f'{why}\n\nFollow the advice of the coordinator, fix it, and return the complete corrected module.'}]
    for i in range(1, TRIES+1):
        t = time.time(); text, u, fin = chat(w, msgs, max_tokens=6000, temperature=0.2 if not same else 0.7, think=i > 1); k += 1
        bl = re.findall(r'```\w*\s*\n(.*?)```', text, re.S); code = max(bl, key=len) if bl else ''; (c.dir/f'answer{k}.py').write_text(code or text); why = check(c, code) if code else 'There was no complete code block in the answer.'; (c.dir/f'result{k}.txt').write_text(why); written += u.get('completion_tokens') or 0; c.save(attempts=k, written=written)
        log(card=c.id, agent=c.agent, attempt=k, ok=not why, s=round(time.time()-t), tokens=u.get('completion_tokens'), why=why[-170:])
        if not why:
            old.write_text(code)
            with LOCK: subprocess.run(['git', '-C', str(R), 'add', c.target], check=True); subprocess.run(['git', '-C', str(R), 'commit', '-q', f'--author=Dory ({c.agent}) <dory@nicklabs.local>', '-m', f'{c.target} by Dory agent {c.agent}', '--', c.target], check=True)
            c.save(status='done', guided=bool(guide), seconds=round(time.time()-t0)); return
        key = re.sub(r'\d+', '', why)[-300:]; same = same+1 if key == last else 0; last = key
        if same >= 2: break
        msgs = base+[{'role': 'assistant', 'content': f'```python\n{code}\n```' if code else text[-1500:] or '(nothing)'}, {'role': 'user', 'content': why+'\n\nFind the cause, fix it, and return the complete corrected module.'}]
    c.save(status='blocked'); log(card=c.id, agent=c.agent, blocked=True)
def loop(host, w, only):
    fails = 0; turn = 0
    while fails < 6:
        cs = [Card(f) for f in sorted((R/'cards').glob('*.md'))]; mine = [c for c in cs if c.agent.startswith(host) and (not only or c.id in only) and c.open_()]; done = {c.id for c in cs if c.st['status'] == 'done'}
        ready = sorted((c for c in mine if all(n in done for n in c.needs)), key=lambda c: ((int(c.agent[-1])-1-turn) % 3, len(c.needs)))
        if not ready:
            if not mine or not any(c.open_() for c in cs if c.id not in {m.id for m in mine}): return
            time.sleep(3); continue
        c = ready[0]; turn = int(c.agent[-1]) % 3; c.save(status='working')
        try: work(c, w, host); fails = 0
        except (OSError, RuntimeError, ValueError) as e: c.save(status='open'); fails += 1; log(card=c.id, worker=host, error=repr(e)[:250]); time.sleep(15*fails)
if __name__ == '__main__':
    W = json.loads((R/'config/workers.json').read_text()); th = [threading.Thread(target=loop, args=(h, W[n], sys.argv[1:])) for h, n in (('ps4', 'ps4-fat'), ('laptop', 'laptop'))]; [t.start() for t in th]; [t.join() for t in th]
    for f in sorted((R/'cards').glob('*.md')): c = Card(f); print(f'{c.id:11} {c.agent:9} {c.st["status"]:8} attempts {c.st["attempts"]}')
