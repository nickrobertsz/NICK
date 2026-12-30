from trees import *
from nick.gate import blockers
from nick.model import diag
d = [diag('B','f',[9,10],1,2), diag('Z','f',[3,4],1,2), diag('A','f',[3,4],1,2)]; r = blockers(d,None,'development'); eq([x['code'] for x in r], ['A','Z','B']); eq([x['code'] for x in d], ['B','Z','A']); eq([x['code'] for x in blockers(d,None,'release')], ['A','Z','B'])
G = g(gf('p','i32','i32',[('hole',[],{'label':'H1'},{},'i32')]), gcompute()['functions'][0], gf('q','i32','[i32]',[('hole',[],{'label':'H2'},{},'[i32]')]))
eq(blockers([],G,'development'), []); eq(blockers([],G,'release'), [diag('UNRESOLVED_HOLE','p',[0,1],'i32','?H1'), diag('UNRESOLVED_HOLE','q',[0,1],'[i32]','?H2')])
P = lambda i, c, a: {'id':i,'target':'p','statement':'s','contract':c,'accepted':a}; ps = [P('P1',True,False),P('P2',True,True),P('P3',False,False)]
eq(blockers([],gcompute(),'release',ps), [diag('UNCONFIRMED_PROPOSAL','p',[0,0],'an accepted or withdrawn proposal','P1')]); eq(blockers([],gcompute(),'development',ps), [])
