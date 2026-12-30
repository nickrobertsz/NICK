v0.0.2 changes three things. Keep everything else as it is.
1. Holes can stand anywhere, so the check for duplicate labels moves out of `check_names` into `check_stage`. In `check_names` delete the block `if fn['body']['op'] == 'hole': ...` with its if and else.
2. Give `check_stage` one more parameter at the end, `seen_holes`, and pass it in the call from `check_names` and in every recursive call.
3. In `check_stage` the hole case becomes:
```python
    if node['op'] == 'hole':
        if node['label'] in seen_holes:
            diagnostics.append(diag('DUPLICATE_HOLE', where, node['span'], 'a unique hole label', node['label']))
        seen_holes.add(node['label'])
        return
```
and there is a new case, and `sum` also covers `count`:
```python
    if node['op'] == 'neg':
        check_stage(node['operand'], scope, where, target, diagnostics, seen_holes)
        return
    if node['op'] in ('sum', 'count', 'unknown'):
        check_stage(node['source'], scope, where, target, diagnostics, seen_holes)
        return
```
