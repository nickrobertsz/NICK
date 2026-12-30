from trees import *
from nick.checktypes import check_types
def ck(*fs): m = mod(*fs); return m, check_types(m)
def full(d): return [(x['code'], x['target'], x['span'], x['expected'], x['actual']) for x in d]
m, d = ck(compute()); eq(d, []); b = m['functions'][0]['body']; eq((b['type'], b['source']['type'], b['source']['body']['type'], b['source']['body']['left']['type'], b['source']['source']['source']['type'], b['source']['source']['right']['type']), ('i32','[i32]','i32','i32','[i32]','i32'))
D = 'Duration<ms>'; eq(ck(fn('e','t',D,D,N('t')))[1], [])
eq(full(ck(fn('e','t',D,'Duration<s>',N('t')))[1]), [('UNIT_MISMATCH','e',[3,4],'Duration<s>',D)])
eq(full(ck(fn('e','t',D,'i32',N('t')))[1]), [('TYPE_MISMATCH','e',[3,4],'i32',D)])
eq(full(ck(fn('e','t',D,'i32',B('add',N('t'),I(1))))[1]), [('TYPE_MISMATCH','e',[3,4],'i32',D)])
eq(full(ck(fn('f','xs','[i32]','[i32]',I(3)))[1]), [('TYPE_MISMATCH','f',[1,2],'[i32]','i32')])
eq(full(ck(fn('f','xs','[i32]','[i32]',M(S(N('xs'),'f/stage/1'),'x',N('x','f/stage/2'),'f/stage/2')))[1]), [('TYPE_MISMATCH','f/stage/2',[5,40],'[i32]','i32')])
eq(full(ck(fn('f','xs','[i32]','[i32]',M(N('xs'),'x',N('xs'),'f/stage/1')))[1]), [('TYPE_MISMATCH','f/stage/1',[3,4],'i32','[i32]')])
eq(full(ck(fn('f','xs','[i32]','[i32]',F(N('xs'),'x',N('xs'),B('mul',N('xs'),I(1)),'f/stage/1')))[1]), [('TYPE_MISMATCH','f/stage/1',[3,4],'i32','[i32]')]*2)
m, d = ck(fn('f','xs','[i32]',D,H('A'))); eq((d, m['functions'][0]['body']['type']), ([], D))
m, d = ck(fn('f','xs','[i32]','i32',S(U(B('add',N('q',None),I(1)),'f/stage/1'),'f/stage/2'))); eq(d, []); eq((m['functions'][0]['body']['source']['type'], m['functions'][0]['body']['source']['source']['left']['type']), ('unknown','unknown'))
m, d = ck(fn('f','xs','[i32]','[i32]',U(N('xs'),'f/stage/1'))); eq(d, [])
