---
agent: laptop-2
target: nick/lower.py
test: tests/cards/test_lower.py
needs: 
---
Turns a graph into the instruction stream. `from nick import VERSION`
`lower(graph)` returns the artifact (see the interfaces).
Per function: `code = []`, a dict of the nodes by id, a dict `slot_of = {'param': 0}`, `slots = 1`; write a recursive `emit(id)`:
- int: `['const', value]`. name: `['load', slot_of[binding]]`.
- add, sub, mul: emit left, emit right, then `[op, id]`.
- sum: emit source, then `['sum', id]`.
- map and filter: emit source; the lambda variable gets a new slot: `slot_of[path] = slots`, then `slots += 1`; append `begin = ['begin', op, slot, None]`; emit the body (map: operands[1]; filter: operands[1], operands[2], then `['gt']`); then `begin[3] = len(code)` and append `['end']`.
- hole: `['hole', label]`.
After emit(root) append `['return']`. `slots` counts the parameter and all lambda variables. Do not change the graph.
