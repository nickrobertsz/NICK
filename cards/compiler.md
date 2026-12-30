---
agent: laptop-2
target: nick/compiler.py
test: tests/cards/test_compiler.py
needs: parser, names, checktypes, graph, lower, gate
---
Connects the stages. `import sys`; `from nick.parser import parse_module`, `from nick.names import check_names`, `from nick.checktypes import check_types`, `from nick.graph import build_graph`, `from nick.lower import lower`, `from nick.gate import blockers`
`compile_source(source, mode='development', proposals=())` returns `{'ok', 'mode', 'diagnostics', 'graph', 'artifact'}`.
1. mode is not `'development'` or `'release'`: raise ValueError.
2. The tree can be as deep as the source is long: `old = sys.getrecursionlimit()`, set the limit to `max(old, 20 * len(source) + 10000)`, and set it back in a `finally`.
3. parse_module. The module is None: only its diagnostics. Otherwise add the diagnostics of check_names, then of check_types (always in this order, also after an unknown stage).
4. No diagnostics: `graph = build_graph(module)`; otherwise graph is None.
5. `diagnostics = blockers(diagnostics, graph, mode, proposals)`. When this list is empty: ok is True and artifact = lower(graph); otherwise ok is False and artifact is None. The graph stays in the result (a release build blocked by a hole still has its graph).
6. diagnostics are sorted by (span start, code).
The same source and options always give an equal result.
