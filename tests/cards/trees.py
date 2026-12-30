"""Hand-made syntax trees and graphs, so that every module can be tested without the others."""
def I(v): return {'op': 'int', 'value': v, 'span': [1, 2]}
def N(n, b='param'): return {'op': 'name', 'name': n, 'binding': b, 'span': [3, 4]}
def B(op, l, r, span=(5, 9)): return {'op': op, 'left': l, 'right': r, 'span': list(span)}
def G_(x): return {'op': 'neg', 'operand': x, 'span': [70, 72]}
def C(src, path): return {'op': 'count', 'source': src, 'path': path, 'span': [5, 41]}
def F(src, v, l, r, path, cmp='gt'): return {'op': 'filter', 'source': src, 'cmp': cmp, 'var': v, 'var_span': [6, 7], 'left': l, 'right': r, 'path': path, 'span': [5, 20]}
def M(src, v, b, path): return {'op': 'map', 'source': src, 'var': v, 'var_span': [8, 9], 'body': b, 'path': path, 'span': [5, 30]}
def S(src, path): return {'op': 'sum', 'source': src, 'path': path, 'span': [5, 40]}
def H(label): return {'op': 'hole', 'label': label, 'span': [50, 55]}
def U(src, path): return {'op': 'unknown', 'source': src, 'name': 'summ', 'name_span': [60, 64], 'path': path, 'span': [5, 64]}
def fn(name, param, pt, rt, body): return {'name': name, 'name_span': [0, 1], 'param': param, 'param_span': [2, 3], 'param_type': pt, 'return_type': rt, 'return_span': [4, 5], 'body': body, 'span': [0, 99]}
def mod(*f): return {'functions': list(f)}
def compute(v='x', p='xs', name='compute'):
    a, b, c = (f'{name}/stage/{k}' for k in (1, 2, 3))
    return fn(name, p, '[i32]', 'i32', S(M(F(N(p), v, N(v, a), I(0), a), v, B('mul', N(v, b), N(v, b)), b), c))
def g(*fs): return {'functions': list(fs)}
def gf(name, pt, rt, nodes, param='x'):
    """nodes: list of (op, operands, extra meaning, extra display, type)"""
    out = [{'id': f'n{i+1}', 'op': o, 'type': t, 'operands': list(a), **m, 'display': {'span': [i, i+1], **d}} for i, (o, a, m, d, t) in enumerate(nodes)]
    return {'name': name, 'param_type': pt, 'return_type': rt, 'root': out[-1]['id'], 'nodes': out, 'display': {'param': param, 'span': [0, 9]}}
def gcompute():
    a, b, c = (f'compute/stage/{k}' for k in (1, 2, 3)); L = '[i32]'
    return g(gf('compute', L, 'i32', [('name', [], {'binding': 'param'}, {'name': 'xs'}, L), ('name', [], {'binding': a}, {'name': 'x'}, 'i32'), ('int', [], {'value': 0}, {}, 'i32'), ('filter', ['n1', 'n2', 'n3'], {'path': a, 'cmp': 'gt'}, {'var': 'x'}, L),
        ('name', [], {'binding': b}, {'name': 'x'}, 'i32'), ('name', [], {'binding': b}, {'name': 'x'}, 'i32'), ('mul', ['n5', 'n6'], {}, {}, 'i32'), ('map', ['n4', 'n7'], {'path': b}, {'var': 'x'}, L), ('sum', ['n8'], {'path': c}, {}, 'i32')], 'xs'))
def eq(got, want, what=''):
    assert got == want, f'{what}\n  got:  {got!r}\n  want: {want!r}'
def codes(ds): return [(d['code'], d['target'], d['span']) for d in ds]
