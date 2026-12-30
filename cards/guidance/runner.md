Fix exactly these points and keep the rest.
1. `end`: write `frame = frames[-1]` (look, do not pop). Only in the last else branch, when there are no more elements: `frames.pop()`, then push `frame['out']`, then pc += 1.
2. After the UNKNOWN_FUNCTION check: `problem = check_value(value, f['param_type'])`; when problem is not None return the BAD_INPUT result with `'detail': problem`. check_value is used nowhere else.
3. add, sub, mul: `operation = {'add': arith.add, 'sub': arith.sub, 'mul': arith.mul}[instr[0]]`, then `stack.append(operation(left, right))`. sum: `stack.append(arith.total(stack.pop()))`. Do no arithmetic yourself.
4. Both: the exception is `arith.Overflow`: `except arith.Overflow: return {'status': 'error', 'code': 'OVERFLOW', 'at': instr[1]}`.
5. gt: push `left > right`.
6. Put the while loop into `try: ... except MemoryError: return {'status': 'error', 'code': 'RESOURCE_EXHAUSTED', 'detail': 'out of memory'}`.
