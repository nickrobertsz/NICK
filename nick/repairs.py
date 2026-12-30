"""Repairs: simple string edit-distance helpers."""

from nick.model import STAGES


def within_one(a: str, b: str) -> bool:
    """True when b is one edit from a (insert, delete, or substitute)."""
    if len(a) > len(b):
        a, b = b, a
    if len(b) - len(a) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))


def suggest(name: str, names: tuple[str, ...] = STAGES) -> str | None:
    """Return the unique word in names within one edit of name."""
    hits = [n for n in names if within_one(name, n)]
    return hits[0] if len(hits) == 1 else None



