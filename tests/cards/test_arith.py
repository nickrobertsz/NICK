from trees import eq
from nick.arith import add, sub, mul, total, Overflow
A, Z = -2147483648, 2147483647
def over(f, *a):
    try: r = f(*a)
    except Overflow: return
    raise AssertionError(f'{f.__name__}{a} gave {r}, Overflow expected')
eq([add(2, 3), sub(2, 3), mul(-4, 3), add(Z, 0), sub(A, 0), mul(-1, Z), add(A, Z), mul(65536, -32768)], [5, -1, -12, Z, A, -Z, -1, A])
over(add, Z, 1); over(sub, A, 1); over(mul, 46341, 46341); over(mul, A, -1); over(sub, 0, A); over(add, A, -1)
eq([total([]), total([1, 2, 3]), total([A, Z])], [0, 6, -1]); over(total, [Z, 1, -1]); over(total, [A, -1, 1])
from nick.arith import neg
eq([neg(5), neg(-5), neg(0), neg(Z)], [-5, 5, 0, -Z]); over(neg, A)
