---
agent: laptop-3
target: nick/gate.py
test: tests/cards/test_gate.py
needs: 
---
Decides if a build may give an artifact. `from nick.model import diag`
`blockers(diagnostics, graph, mode, proposals=())` returns a NEW list sorted by (span start, code):
- all given diagnostics, in both modes;
- only in mode `'release'`, when graph is not None: for every hole node of every function `diag('UNRESOLVED_HOLE', function name, node display span, node type, '?' + label)`;
- only in mode `'release'`: for every proposal (a dict `{'id', 'target', 'statement', 'contract': bool, 'accepted': bool}`) with contract True and accepted False `diag('UNCONFIRMED_PROPOSAL', its target, [0, 0], 'an accepted or withdrawn proposal', its id)`.
