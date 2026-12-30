from trees import *
from nick.names import check_names
def raw(n):
    for k, v in list(n.items()):
        if isinstance(v, dict): raw(v)
    if n.get('op') == 'name': n.pop('binding')
    return n
def ck(*fs):
    [raw(f['body']) for f in fs]; m = mod(*fs); return m, check_names(m)
m, d = ck(compute()); eq(d, []); b = m['functions'][0]['body']['source']
eq((b['body']['left']['binding'], b['source']['left']['binding'], b['source']['source']['binding']), ('compute/stage/2','compute/stage/1','param'))
m, d = ck(fn('f','x','i32','i32',B('add',N('y'),N('x')))); eq(codes(d), [('UNBOUND_NAME','f',[3,4])]); eq((d[0]['expected'], d[0]['actual'], m['functions'][0]['body']['left']['binding'], m['functions'][0]['body']['right']['binding']), (['x'],'y',None,'param'))
m, d = ck(fn('f','xs','[i32]','[i32]',M(N('xs'),'xs',N('xs'),'f/stage/1'))); eq(codes(d), [('SHADOWED_NAME','f/stage/1',[8,9])])
inner = S(M(N('xs'),'x',N('x'),'f/stage/1/stage/1'),'f/stage/1/stage/2'); m, d = ck(fn('f','xs','[i32]','[i32]',M(N('xs'),'x',inner,'f/stage/1'))); eq(codes(d), [('SHADOWED_NAME','f/stage/1/stage/1',[8,9])])
inner = S(M(N('xs'),'y',B('add',N('y'),N('x')),'f/stage/1/stage/1'),'f/stage/1/stage/2'); m, d = ck(fn('f','xs','[i32]','[i32]',M(N('xs'),'x',inner,'f/stage/1'))); eq(d, []); q = m['functions'][0]['body']['body']['source']['body']; eq((q['left']['binding'], q['right']['binding']), ('f/stage/1/stage/1','f/stage/1'))
m, d = ck(fn('f','xs','[i32]','[i32]',M(M(N('x'),'x',N('x'),'f/stage/1'),'y',N('x'),'f/stage/2'))); eq(codes(d), [('UNBOUND_NAME','f',[3,4]),('UNBOUND_NAME','f/stage/2',[3,4])], 'a lambda variable is not visible in its source or in later stages'); eq(d[1]['expected'], ['xs','y'])
m, d = ck(fn('f','f','i32','i32',N('f')), fn('g','x','i32','i32',H('A')), fn('f','x','i32','i32',H('A')), fn('A','x','i32','i32',N('g'))); eq(sorted(codes(d)), [('DUPLICATE_FUNCTION','f',[0,1]),('DUPLICATE_HOLE','f',[50,55]),('UNBOUND_NAME','A',[3,4])])
m, d = ck(fn('f','xs','[i32]','i32',U(N('zz'),'f/stage/1'))); eq(codes(d), [('UNBOUND_NAME','f',[3,4])])
m, d = ck(fn('f','x','i32','i32',B('add',G_(N('x')),G_(N('q'))))); eq(codes(d), [('UNBOUND_NAME','f',[3,4])]); eq(m['functions'][0]['body']['left']['operand']['binding'], 'param')
m, d = ck(fn('f','xs','[i32]','i32',C(F(N('xs'),'x',N('x'),H('A'),'f/stage/1'),'f/stage/2')), fn('g','x','i32','i32',B('mul',H('B'),G_(H('A'))))); eq(codes(d), [('DUPLICATE_HOLE','g',[50,55])], 'holes inside expressions count too'); eq((d[0]['expected'], d[0]['actual'], m['functions'][0]['body']['source']['left']['binding']), ('a unique hole label','A','f/stage/1'))
m, d = ck(fn('f','xs','[i32]','[i32]',M(N('xs'),'x',B('add',H('A'),H('A')),'f/stage/1'))); eq(codes(d), [('DUPLICATE_HOLE','f/stage/1',[50,55])])
