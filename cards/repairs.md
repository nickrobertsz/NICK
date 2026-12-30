---
agent: laptop-3
target: nick/repairs.py
test: tests/cards/test_repairs.py
needs: 
---
`from nick.model import STAGES`
- `within_one(a, b)`: True when b can be made from a with exactly ONE insertion, deletion or substitution of a character. Equal words: False. A swap of two neighbours is two edits: False.
- `suggest(name, names=STAGES)`: the only word in `names` that is within_one of `name`; None when there is none or more than one.
