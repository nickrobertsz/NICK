v0.0.2 changes three things in `emit`. Keep everything else as it is.
1. `elif op in ('sum', 'count'):` emits the operand, then `code.append([op, node_id])`.
2. New case: `elif op == 'neg':` emits `node['operands'][0]`, then `code.append(['neg', node_id])`.
3. In the filter, `code.append(['gt'])` becomes `code.append([node['cmp']])`.
The version comes from `from nick import VERSION`, as before.
