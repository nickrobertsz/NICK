from trees import eq
from nick.repairs import within_one, suggest
for a, b, w in (('summ','sum',1),('su','sum',1),('sun','sum',1),('sum','sum',0),('usm','sum',0),('smu','sum',0),('avg','sum',0),('fiter','filter',1),('filtre','filter',0),('xmap','map',1),('ma','map',1),('m','map',0),('','a',1),('','',0),('mapss','map',0),('Sum','sum',1),('abcd','abxd',1),('aabb','ab',0)): eq(within_one(a, b), bool(w), f'{a} {b}'); eq(within_one(b, a), bool(w), f'{b} {a}')
eq([suggest(x) for x in ('summ','mp','filterr','avg','mean','sum','')], ['sum','map','filter',None,None,None,None]); eq(suggest('cat',('cart','bat')), None); eq(suggest('cat',('cart','dog')), 'cart')
