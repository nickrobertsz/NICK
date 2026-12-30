---
agent: ps4-2
target: nick/names.py
test: tests/cards/test_names.py
needs: 
---
`from nick.model import diag`
`check_names(module)` returns a list of diagnostics and sets `binding` on every `name` node (see the interfaces).
- Walk every function body with a dict `scope` (name -> binding), at first `{param: 'param'}`, and `where`, the target for diagnostics, at first the function name.
- Name not in scope: `binding = None` and `diag('UNBOUND_NAME', where, span, sorted(scope), name)`.
- filter and map: first walk `source` with the OUTER scope and outer `where`. Then, when `var` is already in scope: `diag('SHADOWED_NAME', path, var_span, 'a new name', var)`. Then walk the lambda parts (`left` and `right`, or `body`) with a NEW dict `{**scope, var: path}` and `where = path`. The names of a finished stage are free again for the next one.
- `sum` and `unknown`: walk `source`. `int` and `hole`: nothing.
- Function names are not values: they are not in scope, and a parameter may have the name of a function.
- The second function with the same name: `diag('DUPLICATE_FUNCTION', name, name_span, 'a unique function name', name)`. The second hole with the same label in the module: `diag('DUPLICATE_HOLE', function name, span of the hole, 'a unique hole label', label)`.
