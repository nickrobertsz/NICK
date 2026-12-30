import copy, json
from trees import *
from nick.graph import build_graph, serialize, find_node
def typed(f):
    def t(n):
        for v in n.values():
            if isinstance(v, dict): t(v)
        n['type'] = '[i32]' if n['op'] in ('filter','map') or n.get('binding') == 'param' else 'i32'
    t(f['body']); return f
m = mod(typed(compute())); keep = copy.deepcopy(m); G = build_graph(m); eq(m, keep, 'the module was changed')
want = gcompute(); f, w = G['functions'][0], want['functions'][0]
eq(f['display'], {'param':'xs','span':[0,99]}); eq((f['name'], f['param_type'], f['return_type'], f['root']), ('compute','[i32]','i32','n9'))
for a, b in zip(f['nodes'], w['nodes']): eq({k: v for k, v in a.items() if k != 'display'}, {k: v for k, v in b.items() if k != 'display'}); eq({k: v for k, v in a['display'].items() if k != 'span'}, {k: v for k, v in b['display'].items() if k != 'span'})
eq(len(f['nodes']), 9); eq(f['nodes'][8]['display']['span'], [5,40]); eq(set(f), {'name','param_type','return_type','root','nodes','display'})
s = serialize(G); eq(G, build_graph(m), 'serialize changed the graph'); j = json.loads(s); assert 'display' not in s and '"xs"' not in s, s; eq(s, json.dumps(j, sort_keys=True, separators=(',',':')))
eq(serialize(build_graph(mod(typed(compute('y','q'))))), s, 'names of variables are display only'); assert serialize(build_graph(mod(typed(compute(name='other'))))) != s
h = typed(fn('p','c','i32','i32',H('H001'))); h['body']['type'] = 'i32'; G2 = build_graph(mod(typed(compute()), h)); n = G2['functions'][1]['nodes']; eq(n, [{'id':'n1','op':'hole','type':'i32','operands':[],'label':'H001','display':{'span':[50,55]}}])
q = lambda a, b: serialize(build_graph(mod(typed(fn('f','x','i32','i32',B('sub',I(a),I(b))))))); assert q(1,2) != q(2,1)
eq(find_node(G2,'p','n1')['op'], 'hole'); eq((find_node(G2,'p','n2'), find_node(G2,'zz','n1')), (None, None))
k = typed(fn('k','xs','[i32]','i32',C(F(N('xs'),'x',G_(N('x','k/stage/1')),I(-3),'k/stage/1','le'),'k/stage/2'))); n = build_graph(mod(k))['functions'][0]['nodes']
eq([(a['op'], a['operands']) for a in n], [('name',[]),('name',[]),('neg',['n2']),('int',[]),('filter',['n1','n3','n4']),('count',['n5'])]); eq((n[4]['cmp'], n[4]['path'], n[5]['path'], n[3]['value'], 'cmp' in n[5]), ('le','k/stage/1','k/stage/2',-3,False))
w = lambda c: serialize(build_graph(mod(typed(fn('k','xs','[i32]','[i32]',F(N('xs'),'x',N('x','k/stage/1'),I(1),'k/stage/1',c)))))); assert w('lt') != w('le'), 'the comparison is part of the meaning'
