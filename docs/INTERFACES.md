# NICK v0.0.2: shared interfaces

NICK is a tiny pure language. Example:

```nick
fn compute(xs: [i32]) -> i32 =
    xs |> filter(x => x > 0) |> map(x => x * x) |> sum
```

## Grammar

```ebnf
module   = function { function } ;
function = "fn" id "(" id ":" type ")" "->" type "=" body ;
type     = "i32" | "[" "i32" "]" | "Duration" "<" unit ">" ;
unit     = "s" | "ms" | "us" ;
body     = expr ;
expr     = sum { "|>" stage } ;
stage    = "filter" "(" id "=>" sum compare sum ")" | "map" "(" id "=>" sum ")" | "sum" | "count" ;
compare  = ">" | "<" | ">=" | "<=" | "==" | "!=" ;
sum      = product { ("+" | "-") product } ;
product  = atom { "*" atom } ;
atom     = id | integer | "-" atom | "?" id | "(" expr ")" ;
```

`fn i32 Duration filter map sum` are reserved words. `s ms us` are ordinary identifiers, and `count` is one too: it is a stage only directly after `|>`.

## Data: plain dicts, lists, strings and ints (no classes)

**Span**: `[start, end]`, zero-based, half-open, in UTF-8 BYTES of the source.

**Type**: one of the strings `'i32'`, `'[i32]'`, `'Duration<s>'`, `'Duration<ms>'`, `'Duration<us>'`, and `'unknown'` after an error.

**Token**: `{'kind': k, 'text': t, 'span': span}`. kind is `'id'`, `'int'`, `'eof'`, or the text itself for reserved words and symbols (kind `'fn'`, `'|>'`, `'('` ...).

**Module** (syntax tree): `{'functions': [function, ...]}`

**Function**: `{'name', 'name_span', 'param', 'param_span', 'param_type', 'return_type', 'return_span', 'body', 'span'}`; body is a node.

**Node** (always has `op` and `span`):

| op | other keys |
|---|---|
| `'int'` | `value` |
| `'name'` | `name` |
| `'add'` `'sub'` `'mul'` | `left`, `right` (nodes) |
| `'neg'` | `operand` (node); a minus directly before an integer is not a neg but an int with a negative value |
| `'filter'` | `source`, `left`, `right` (nodes), `cmp` (one of `'gt'` `'lt'` `'ge'` `'le'` `'eq'` `'ne'`: keeps x when left cmp right), `var`, `var_span`, `path` |
| `'map'` | `source`, `body` (nodes), `var`, `var_span`, `path` |
| `'sum'` `'count'` | `source`, `path` |
| `'unknown'` | `source`, `name`, `name_span`, `path` (a stage with an unknown name) |
| `'hole'` | `label` (anywhere a value can stand; its type is the type that its place needs) |

`a |> f |> g` is nested: g's `source` is f, f's `source` is a. `var` is visible in `left`, `right`, `body` of its own stage and NOT in its `source`.

**path** names a stage: `compute/stage/1`, `compute/stage/2` in source order, counting from 1 in the function. Stages written inside the lambda of stage 2 are `compute/stage/2/stage/1` and so on.

**Added by the checker** to every node: `type`. To every `name` node: `binding`, which is `'param'` or the path of the stage whose `var` it is (or None when unbound).

**Diagnostic**: made with `diag(code, target, span, expected, actual)` from `nick.model`. target is the function name, or the path of the innermost stage around the error.

| code | when |
|---|---|
| `UNSUPPORTED_SYNTAX` | text outside the grammar |
| `LITERAL_RANGE` | integer literal above 2147483647 |
| `UNKNOWN_STAGE` | identifier after `|>` that is no stage |
| `UNBOUND_NAME` `SHADOWED_NAME` `DUPLICATE_FUNCTION` `DUPLICATE_HOLE` | names |
| `TYPE_MISMATCH` `UNIT_MISMATCH` | types |
| `UNRESOLVED_HOLE` | open hole in a release build |

**Graph** (flat, made from a checked module): `{'functions': [gfunction, ...]}`
gfunction: `{'name', 'param_type', 'return_type', 'root': node id, 'nodes': [gnode, ...], 'display': {'param': name, 'span': span}}`
gnode: `{'id': 'n1', 'op', 'type', 'operands': [ids], 'display': {...}}` plus the meaning of the op: `value` (int), `binding` (name), `path` (filter, map, sum, count), `cmp` (filter), `label` (hole). operands: add/sub/mul [left, right]; filter [source, left, right]; map [source, body]; sum and count [source]; neg [operand]. display holds `span`, and `name` for a name node, `var` for filter and map. Nodes are listed and numbered n1, n2, ... in evaluation order: all operands (in the order above) before the node itself. Numbering starts again in every function.

**Artifact** (instruction stream): `{'version': '0.0.2', 'functions': {name: {'param_type', 'return_type', 'slots': count, 'code': [instruction, ...]}}}`
A stack machine. Slot 0 holds the parameter. Instructions are lists:

| instruction | effect |
|---|---|
| `['const', n]` | push n |
| `['load', slot]` | push slots[slot] |
| `['add', id]` `['sub', id]` `['mul', id]` | pop right, pop left, push the checked result; on overflow stop with at=id |
| `['neg', id]` | pop a value, push the checked negative; on overflow stop with at=id |
| `['gt']` `['lt']` `['ge']` `['le']` `['eq']` `['ne']` | pop right, pop left, push the result (True or False) of left > right, <, >=, <=, ==, != |
| `['begin', kind, slot, end]` | kind `'map'` or `'filter'`; pop a list; loop over it with the element in slots[slot]; the body is the code between begin and the instruction with index `end`. Empty list: push `[]` and continue at end + 1 |
| `['end']` | pop the result of the body; map: append it; filter: append the element when it is True. Next element: back to the first body instruction. No more elements: push the new list and go on |
| `['sum', id]` | pop a list, add from 0 in order with checks, push; on overflow stop with at=id |
| `['count', id]` | pop a list, push its length |
| `['hole', label]` | stop: unresolved |
| `['return']` | the value on the stack is the result |

**Run result**: `{'status': 'ok', 'value': v}` or `{'status': 'error', 'code': 'OVERFLOW', 'at': id}` or `{'status': 'unresolved', 'code': 'UNRESOLVED_HOLE', 'label': label}` or `{'status': 'error', 'code': 'BAD_INPUT' or 'UNKNOWN_FUNCTION', 'detail': text}`.

**Host values**: i32 is a Python int (never bool); `[i32]` a list of them; a duration is `{'count': int, 'unit': 'ms'}` with the unit always given.
