import copy
from trees import eq
from nick.runner import run
C = [['load',0],['begin','filter',1,5],['load',1],['const',0],['gt'],['end'],['begin','map',2,10],['load',2],['load',2],['mul','n7'],['end'],['sum','n9'],['return']]
N2 = [['load',0],['begin','map',1,9],['load',0],['begin','map',2,7],['load',1],['load',2],['mul','n4'],['end'],['sum','n6'],['end'],['return']]
A = {'version':'0.0.1','functions':{'compute':{'param_type':'[i32]','return_type':'i32','slots':3,'code':C},'nest':{'param_type':'[i32]','return_type':'[i32]','slots':3,'code':N2},
 'tick':{'param_type':'i32','return_type':'i32','slots':1,'code':[['load',0],['const',1],['add','n3'],['return']]},'m':{'param_type':'i32','return_type':'i32','slots':1,'code':[['const',1],['load',0],['sub','n3'],['return']]},
 'h':{'param_type':'i32','return_type':'i32','slots':1,'code':[['hole','H001'],['return']]},'e':{'param_type':'Duration<ms>','return_type':'Duration<ms>','slots':1,'code':[['load',0],['return']]},'id':{'param_type':'[i32]','return_type':'[i32]','slots':1,'code':[['load',0],['return']]}}}
K = copy.deepcopy(A); ok = lambda v: {'status':'ok','value':v}; ov = lambda i: {'status':'error','code':'OVERFLOW','at':i}
for v, w in (([-4,0,2,3],ok(13)),([],ok(0)),([-1,0],ok(0)),([46341],ov('n7')),([46340,46340],ov('n9')),([46340,46340,46341],ov('n7')),([-2147483648,1],ok(1))): q = list(v); eq(run(A,'compute',v), w, str(v)); eq(v, q, 'the input was changed')
eq(run(A,'nest',[1,2,3]), ok([6,12,18])); eq(run(A,'nest',[]), ok([]))
eq(run(A,'tick',7), ok(8)); eq(run(A,'tick',2147483647), ov('n3')); eq(run(A,'m',5), ok(-4), 'left minus right')
eq(run(A,'h',1), {'status':'unresolved','code':'UNRESOLVED_HOLE','label':'H001'})
eq(run(A,'e',{'count':5,'unit':'ms'}), ok({'count':5,'unit':'ms'})); eq(run(A,'e',5)['code'], 'BAD_INPUT'); eq(run(A,'tick',True)['code'], 'BAD_INPUT'); r = run(A,'zz',1); eq((r['status'], r['code'], type(r['detail'])), ('error','UNKNOWN_FUNCTION',str))
v = [1]; r = run(A,'id',v); eq(r, ok([1])); r['value'].append(2); eq(v, [1], 'the result shares the list of the caller'); eq(A, K, 'the artifact was changed')
eq(run(A,'compute',[1]*20000), ok(20000))
try: run({'version':'0.0.1','functions':{'f':{'param_type':'i32','return_type':'i32','slots':1,'code':[['jump',0]]}}},'f',1)
except ValueError: pass
else: raise AssertionError('an unknown instruction must raise ValueError')
