---
agent: laptop-1
target: nick/store.py
test: tests/cards/test_store.py
needs: 
---
Snapshots and drafts in memory. `import copy`
`class Stale(Exception)`.
`class Store` with the attribute `current` (the published revision, at first 0) and:
- `publish(base, source, graph)`: when `base != current` raise Stale and change nothing. Otherwise current += 1, store the snapshot `{'revision', 'source', 'graph', 'definitions'}` and return the new revision. `definitions` maps every function name of the graph to a logical id `'F1'`, `'F2'`, ...: a name keeps the id it had in the PREVIOUS snapshot (revision current - 1); every other name gets a new number that was never used before in this store.
- `snapshot(revision)`: a deep copy of the snapshot; KeyError when there is none. Revision 0 exists from the start: source `''`, graph `{'functions': []}`, definitions `{}`.
- `add_draft(base, source, diagnostics)`: stores `{'draft', 'base', 'source', 'diagnostics'}` and returns its id `'D1'`, `'D2'`, ... It never changes `current`.
- `draft(id)`: a deep copy, KeyError when there is none.
Store deep copies of what comes in, so that later changes outside cannot reach the store.
