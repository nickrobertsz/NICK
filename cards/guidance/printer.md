v0.0.2 changes four things. Keep everything else as it is.
1. `LEVEL` also has `'neg': 3` and `'count': 0`.
2. At the top: `SIGN = {'gt': '>', 'lt': '<', 'ge': '>=', 'le': '<=', 'eq': '==', 'ne': '!='}`, and the filter prints `' ' + SIGN[node['cmp']] + ' '` instead of `' > '`.
3. `if op in ('filter', 'map', 'sum', 'count'):` and the last line of that block becomes `return text(node['operands'][0], 0) + ' |> ' + op`.
4. New case in `render`. A minus before a plain number needs brackets, else it would be read as a negative literal:
```python
        if op == 'neg':
            inner = nodes[node['operands'][0]]
            if inner['op'] == 'int' and inner['value'] >= 0:
                return '-(' + str(inner['value']) + ')'
            return '-' + text(inner['id'], 3)
```
5. Your last answers changed `print_graph`. It must stay exactly as it was, with one newline in the join and with the raised recursion limit for very deep programs (`import sys` at the top):
```python
def print_graph(graph):
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old, 10000 + 5 * sum(len(f['nodes']) for f in graph['functions'])))
    try:
        return '\n'.join(print_function(f) for f in graph['functions'])
    finally:
        sys.setrecursionlimit(old)
```
