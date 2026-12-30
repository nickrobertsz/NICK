from nick.model import I32_MIN, I32_MAX


class Overflow(Exception):
    pass


def add(a, b):
    r = a + b
    if r < I32_MIN or r > I32_MAX:
        raise Overflow
    return r


def sub(a, b):
    r = a - b
    if r < I32_MIN or r > I32_MAX:
        raise Overflow
    return r


def mul(a, b):
    r = a * b
    if r < I32_MIN or r > I32_MAX:
        raise Overflow
    return r


def neg(a):
    return sub(0, a)


def total(values):
    acc = 0
    for v in values:
        acc = add(acc, v)
    return acc
