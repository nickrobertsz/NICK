---
agent: ps4-3
target: nick/runner.py
test: tests/cards/test_runner.py
needs: arith, values
---
The reference runner. It executes only the instruction stream, never source.
`from nick import arith` and `from nick.values import check_value`
`run(artifact, name, value)` returns a run result (see the interfaces) and never changes `value` or `artifact`.
- Unknown function name: UNKNOWN_FUNCTION. `check_value` gives a text: BAD_INPUT with that text as detail.
- `slots = [None] * f['slots']`, slot 0 is the value. `stack`, `frames` (a list, loops can be nested), `pc = 0`, one `while True` loop over `code`, no recursion.
- `begin`: pop the list; when it is empty push `[]` and set pc = end + 1; otherwise push a frame `{'kind', 'items', 'index': 0, 'out': [], 'slot', 'start': pc + 1}`, set the slot to the first element, go on at pc + 1.
- `end`: pop the result into the top frame as described, index += 1; more elements: set the slot, pc = frame start; otherwise pop the frame, push `out`, pc + 1.
- arith.Overflow: `{'status': 'error', 'code': 'OVERFLOW', 'at': id of the instruction}`.
- `hole`: the unresolved result. An unknown instruction: raise ValueError.
- MemoryError anywhere in the loop: `{'status': 'error', 'code': 'RESOURCE_EXHAUSTED', 'detail': 'out of memory'}`.
