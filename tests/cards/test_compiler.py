import sys
from trees import eq, codes
from nick.compiler import compile_source as c
P = 'fn f(x: i32) -> i32 = '; r = c(P+'x + 1'); eq((r['ok'], r['mode'], r['diagnostics']), (True,'development',[])); eq(r['artifact']['functions']['f']['code'], [['load',0],['const',1],['add','n3'],['return']]); eq(set(r), {'ok','mode','diagnostics','graph','artifact'}); eq(r, c(P+'x + 1'))
r = c(P+'?H1'); eq((r['ok'], r['artifact']['functions']['f']['code'][0]), (True,['hole','H1'])); r = c(P+'?H1','release'); eq((r['ok'], r['artifact'], codes(r['diagnostics'])), (False,None,[('UNRESOLVED_HOLE','f',[22,25])])); assert r['graph']
r = c(P+'y + (z |> summ)'); eq((r['ok'], r['artifact'], r['graph'], [d['code'] for d in r['diagnostics']]), (False,None,None,['UNBOUND_NAME','UNBOUND_NAME','UNKNOWN_STAGE']), 'sorted by position')
r = c(P+'x +'); eq((r['ok'], r['graph'], [d['code'] for d in r['diagnostics']]), (False,None,['UNSUPPORTED_SYNTAX']))
p = {'id':'P1','target':'f','statement':'s','contract':True,'accepted':False}; eq((c(P+'x','release',[p])['ok'], c(P+'x','development',[p])['ok'], c(P+'x','release')['ok']), (False,True,True))
old = sys.getrecursionlimit()
for s in (P+'x'+' + 1'*6000, P+'('*6000+'x'+')'*6000): eq(c(s)['ok'], True, 'deep source')
eq(sys.getrecursionlimit(), old, 'the recursion limit must be set back')
try: c(P+'x','fast')
except ValueError: pass
else: raise AssertionError('ValueError expected for an unknown mode')
