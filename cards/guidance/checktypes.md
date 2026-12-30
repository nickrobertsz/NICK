v0.0.2 changes four things. Keep everything else as it is.
1. A hole has the type that its place needs. Give `visit` one more parameter: `def visit(node, where, fn=None, want='i32'):`. The hole case becomes `node['type'] = want` and `return want`.
2. The source of a stage needs a list: `source_type = visit(node['source'], where, fn, '[i32]')`, and in the case `unknown`: `visit(node['source'], where, fn, '[i32]')`.
3. The whole body needs the result type: `visit(fn['body'], fn['name'], fn, fn['return_type'])`.
4. `count` is typed like `sum`: `if node['op'] in ('filter', 'map', 'sum', 'count'):`. New case for the minus:
```python
        if node['op'] == 'neg':
            val = visit(node['operand'], where, fn)
            if val not in ('i32', 'unknown'):
                diagnostics.append(diag('TYPE_MISMATCH', where, node['operand']['span'], 'i32', val))
            node['type'] = 'i32'
            return 'i32'
```
