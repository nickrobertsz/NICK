v0.0.2 changes three things. Keep everything else as it is.
1. In `_add_node`: `elif node['op'] in ('sum', 'count'):` instead of `elif node['op'] == 'sum':`, and a new case `elif node['op'] == 'neg':` with `operands = [_add_node(node['operand'], nodes)]`.
2. The path is also stored for count: `elif node['op'] in ('filter', 'map', 'sum', 'count'):` and `gnode['path'] = node.get('path')`.
3. A filter also stores its comparison, as meaning and not in display. After that whole if/elif chain, before `nodes.append(gnode)`:
```python
    if node['op'] == 'filter':
        gnode['cmp'] = node['cmp']
```
