---
agent: laptop-3
target: nick/evidence.py
test: tests/cards/test_evidence.py
needs: 
---
Records of checks that tools really did. `import copy`
`KINDS = ('test', 'measurement', 'proof', 'assumption')`
`class Evidence`:
- `record(kind, subject, revision, outcome, tool, conditions, dependencies=())`: kind not in KINDS: ValueError. Stores a dict with these keys (dependencies as a list) plus `id` (`'V1'`, `'V2'`, ...) and `'stale': False`; returns the id. Store deep copies.
- `invalidate(revision, subjects=None)`: every record whose `revision` is LOWER than the given one gets `stale = True`; when subjects is given only those records whose `subject` is in it. Nothing is ever deleted and nothing becomes fresh again. Returns the list of ids that changed from fresh to stale.
- `all()`: deep copies of all records in order.
- `counts()`: `{'test': n, 'measurement': n, 'proof': n, 'assumption': n, 'stale': n}`; the four kinds count only records that are not stale, `stale` counts the stale ones.
