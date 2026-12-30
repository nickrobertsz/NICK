Write within_one like this, short and without index juggling:
```
def within_one(a, b):
    if len(a) > len(b):
        a, b = b, a
    if len(b) - len(a) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))
```
suggest: collect `[n for n in names if within_one(name, n)]` and return the word only when the list has exactly one element.
