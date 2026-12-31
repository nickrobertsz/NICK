#!/usr/bin/env python3
"""Prints the result tables of bench/results as Markdown."""
import json
from pathlib import Path
print('| Test | Machine | Language | Kind | Tasks | First answer | Without test hint | Within 4 | Used apply | Tokens out | Tokens in |\n|---|---|---|---|---|---|---|---|---|---|---|')
for f in sorted((Path(__file__).parent/'results').glob('*.jsonl')):
    rows = [json.loads(l) for l in f.read_text().splitlines()]
    _, test, host = f.stem.replace('test', 'test-', 1).split('-')
    for lang in ('NickLang', 'NickLangHelp', 'Python'):
        for kind in ('write', 'change', 'repair', 'defer'):
            r = [x for x in rows if x['lang'] == lang and x['kind'] == kind]
            if r: print('|', ' | '.join(map(str, (test, host, {'NickLang': 'NICK', 'NickLangHelp': 'NICK + help', 'Python': 'Python'}[lang], kind, len(r), sum(x['solved'] == 1 for x in r), sum(x['solved'] > 0 and not x['test_hints'] for x in r), sum(x['solved'] > 0 for x in r), sum('apply' in x['how'] for x in r), sum(x['out'] for x in r), sum(x['in'] for x in r)))), '|')
