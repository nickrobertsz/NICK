import copy
from trees import *
from nick.lower import lower
G = gcompute(); k = copy.deepcopy(G); A = lower(G); eq(G, k, 'the graph was changed')
eq(A, {'version':'0.0.2','functions':{'compute':{'param_type':'[i32]','return_type':'i32','slots':3,'code':[['load',0],['begin','filter',1,5],['load',1],['const',0],['gt'],['end'],['begin','map',2,10],['load',2],['load',2],['mul','n7'],['end'],['sum','n9'],['return']]}}})
L = '[i32]'; p = 'f/stage/1'; q = p+'/stage/1'; xs = ('name',[],{'binding':'param'},{'name':'xs'},L)
n = [xs,xs,('name',[],{'binding':p},{'name':'x'},'i32'),('name',[],{'binding':q},{'name':'y'},'i32'),('mul',['n3','n4'],{},{},'i32'),('map',['n2','n5'],{'path':q},{'var':'y'},L),('sum',['n6'],{'path':p+'/stage/2'},{},'i32'),('map',['n1','n7'],{'path':p},{'var':'x'},L)]
A = lower(g(gf('f',L,L,n), gf('h','i32','i32',[('hole',[],{'label':'H1'},{},'i32')])))
eq(A['functions']['f'], {'param_type':L,'return_type':L,'slots':3,'code':[['load',0],['begin','map',1,9],['load',0],['begin','map',2,7],['load',1],['load',2],['mul','n5'],['end'],['sum','n7'],['end'],['return']]})
eq(A['functions']['h'], {'param_type':'i32','return_type':'i32','slots':1,'code':[['hole','H1'],['return']]}); eq(list(A['functions']), ['f','h'])
for c in ('gt','lt','ge','le','eq','ne'):
    n = [xs,('name',[],{'binding':p},{'name':'x'},'i32'),('neg',['n2'],{},{},'i32'),('hole',[],{'label':'H1'},{},'i32'),('filter',['n1','n3','n4'],{'path':p,'cmp':c},{'var':'x'},L),('count',['n5'],{'path':'f/stage/2'},{},'i32')]
    eq(lower(g(gf('f',L,'i32',n)))['functions']['f']['code'], [['load',0],['begin','filter',1,6],['load',1],['neg','n3'],['hole','H1'],[c],['end'],['count','n6'],['return']])
