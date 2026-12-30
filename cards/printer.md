---
agent: laptop-1
target: nick/printer.py
test: tests/cards/test_printer.py
needs: 
---
Renders a graph back to source text. `print_graph(graph)` returns the source of all functions in order, one blank line between two functions, one newline at the end.
Per function: `fn NAME(PARAM: TYPE) -> TYPE =` then a newline, four spaces and the body; PARAM is `display['param']`, the types are printed as they are.
Write `text(id, level)` with a dict of the nodes by id. Levels: 0 = a pipeline may stand here, 1 = an addition may stand here, 2 = a multiplication may stand here, 3 = only an atom. Put the text in parentheses when the level asked for is higher than the level of the node:
- int, name: level 3, the value or `display['name']`.
- mul: level 2, `text(left, 2) + ' * ' + text(right, 3)`.
- add, sub: level 1, `text(left, 1) + ' + ' + text(right, 2)` (or ` - `).
- filter, map, sum: level 0, `text(source, 0)` followed by ` |> filter(v => A > B)` with A and B at level 1, ` |> map(v => A)` with A at level 1, or ` |> sum`; v is `display['var']`.
- hole: `?LABEL`.
The body starts at level 0.
