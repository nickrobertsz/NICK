---
agent: ps4-1
target: nick/parser.py
test: tests/cards/test_parser.py
needs: lexer
---
Recursive descent parser. `from nick.lexer import tokenize`, `from nick.model import diag, SourceError, STAGES, UNITS`
- `parse_module(source)` returns `(module, diagnostics)`. Text outside the grammar: `(None, diagnostics)`, where the diagnostic of the caught SourceError comes after the UNKNOWN_STAGE ones found before it. It never raises SourceError. At least one function; the whole source must be consumed.
- `parse_expression(source)` returns the node of one `expr` that uses the whole text (path prefix `'expr'`). It raises SourceError, also when an unknown stage was found (raise SourceError with that diagnostic).
Use one class with the token list, position `i`, the list `diagnostics`, and a stack of scopes for paths. A scope is `{'path': prefix, 'count': 0}`; a stage does `scope['count'] += 1` and gets `path = f"{scope['path']}/stage/{scope['count']}"`. The scope of a function is its name. For the lambda body of a stage push a scope with the path of that stage, pop it afterwards. A stage counts BEFORE its body is parsed; the source of a pipeline is parsed before its stages.
- Unexpected token: `SourceError(diag('UNSUPPORTED_SYNTAX', target, token span, what was expected, token text or 'end of input'))`; target is the path of the current scope, or `'module'` outside a function.
- After `|>`: `sum`, `filter` or `map` give the stage. An `'id'` token gives the diagnostic `diag('UNKNOWN_STAGE', path of the stage, span of that token, ['filter', 'map', 'sum'], its text)` in `diagnostics` and a node with op `'unknown'`; when a `(` follows, skip to its matching `)` (end of input before it: UNSUPPORTED_SYNTAX). Then go on. Any other token is UNSUPPORTED_SYNTAX.
- `x => ...`: the filter body is `sum > sum`, the map body is `sum` (the grammar rule named sum, additions), NOT `expr`.
- Units: after `Duration <` an `'id'` token whose text is in UNITS.
- `?` id is only a whole body.
Spans: a leaf has the span of its token; a hole covers `?` and the label. A binary node and a stage node start where the FIRST TOKEN of the left operand or the source starts, including an opening parenthesis: remember `start = self.tok()['span'][0]` before parsing the left operand; they end at the end of the last token consumed, including a closing parenthesis. `( expr )` returns the inner node unchanged (its span stays without the parentheses). The function span goes from `fn` to the last token. `return_span` covers the whole return type.
Loops for left associative operators: `left = {'op': ..., 'left': left, 'right': right, 'span': [start, end]}`.
