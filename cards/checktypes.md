---
agent: ps4-2
target: nick/checktypes.py
test: tests/cards/test_checktypes.py
needs: 
---
`from nick.model import diag`
`check_types(module)` returns a list of diagnostics and sets `type` on every node. `binding` is set already on every name node.
Write a recursive `visit(node, where)` that returns the type. `where` is the function name, inside a lambda the `path` of its stage.
- int: `'i32'`. name: binding `'param'` gives the parameter type, None gives `'unknown'`, any other binding `'i32'`.
- add, sub, mul: visit left, then right. Every operand whose type is not `'i32'` and not `'unknown'`: `diag('TYPE_MISMATCH', where, operand span, 'i32', operand type)`. Type `'i32'`.
- filter, map, sum: visit source with the outer `where`. Source type not `'[i32]'` and not `'unknown'`: `diag('TYPE_MISMATCH', path of the stage, source span, '[i32]', source type)`. Then visit the lambda parts with `where = path`; each of them must be `'i32'` like an operand (target path). Type `'[i32]'` for filter and map, `'i32'` for sum.
- unknown stage: visit source; type `'unknown'`.
- hole (whole body): type is the return type of the function.
- Then compare the body type with `return_type`: equal or `'unknown'` is fine; both start with `'Duration<'`: `diag('UNIT_MISMATCH', function name, body span, return_type, body type)`; otherwise TYPE_MISMATCH with the same arguments.
