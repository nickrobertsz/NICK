---
agent: laptop-1
target: nick/graph.py
test: tests/cards/test_graph.py
needs: 
---
`import json`
- `build_graph(module)`: the graph (see the interfaces) of a checked module (every node has `type`, every name node has `binding`). Every key described there, nothing else. The key `display` of a gnode: always `span`; also `name` for op name; also `var` for filter and map. Use a recursive function that adds the operands first, then appends the node and returns its id `f"n{len(nodes) + 1}"`.
- `serialize(graph)`: one string with the meaning only: a copy of the graph WITHOUT the `display` keys (of functions and of nodes), as `json.dumps(..., sort_keys=True, separators=(',', ':'))`. Do not change the graph that was given. Two programs that differ only in whitespace, redundant parentheses or names of parameters and lambda variables give the same string.
- `find_node(graph, function_name, node_id)`: the gnode or None.
