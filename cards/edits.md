---
agent: laptop-3
target: nick/edits.py
test: tests/cards/test_edits.py
needs: 
---
Replaces pieces of a source text in one step, all or nothing.
`splice(source, edits)`: edits is a list of `{'span': [start, end], 'replace': text}`; spans are offsets in the UTF-8 BYTES of the source.
- A span that is not 0 <= start <= end <= length: `{'ok': False, 'code': 'BAD_SPAN', 'edits': [index]}` with the first bad one.
- Two edits conflict when their spans are equal, or when they overlap (`a_start < b_end and b_start < a_end`). Then return `{'ok': False, 'code': 'CONFLICT', 'edits': [i, j]}` with the first such pair, i < j, positions in the list as it was given. Touching spans ([0, 3] and [3, 5]) do not conflict.
- Otherwise `{'ok': True, 'source': new text}`. Work on `source.encode()` and apply the edits from the last to the first, so that the earlier offsets stay right. Do not change the list that was given.
