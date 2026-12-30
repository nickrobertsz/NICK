`nick.arith` now has `neg`. v0.0.2 changes three things in `execute`. Keep everything else as it is.
1. `import operator` at the top, and there `COMPARE = {'gt': operator.gt, 'lt': operator.lt, 'ge': operator.ge, 'le': operator.le, 'eq': operator.eq, 'ne': operator.ne}`. The case `gt` becomes `elif instr[0] in COMPARE:` with `stack.append(COMPARE[instr[0]](left, right))`.
2. New case:
```python
        elif instr[0] == 'neg':
            try:
                stack.append(arith.neg(stack.pop()))
            except arith.Overflow:
                return {'status': 'error', 'code': 'OVERFLOW', 'at': instr[1]}
            pc += 1
```
3. New case:
```python
        elif instr[0] == 'count':
            stack.append(len(stack.pop()))
            pc += 1
```
