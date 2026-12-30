---
agent: ps4-3
target: nick/arith.py
test: tests/cards/test_arith.py
needs: 
---
`from nick.model import I32_MIN, I32_MAX`
- `class Overflow(Exception)`.
- `add(a, b)`, `sub(a, b)`, `mul(a, b)`: the exact integer result when I32_MIN <= result <= I32_MAX, otherwise raise Overflow. Never wrap.
- `total(values)`: starts at 0 and uses `add` for each element in order, so an intermediate sum out of range raises Overflow even when the final sum would fit.
