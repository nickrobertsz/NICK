---
agent: ps4-3
target: nick/values.py
test: tests/cards/test_values.py
needs: 
---
Checks values that the host gives to a function. `from nick.model import I32_MIN, I32_MAX`
`check_value(value, type_)` returns None when the value fits the type, otherwise a short text that says what is wrong.
- `'i32'`: `type(value) is int` (bool is refused) and in range.
- `'[i32]'`: `type(value) is list` and every element is a valid i32; the text names the index of the first bad element.
- `'Duration<U>'`: a dict with exactly the keys `count` and `unit`, count a valid i32, unit equal to U (a plain int is refused: no implicit unit).
- Any other type: a text.
