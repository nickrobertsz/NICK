"""Contract section 06, cases A01 to A13, and B01 to B08 of v0.0.2, on the real parser, checker, instruction stream and runner: python3 tests/acceptance.py"""
import copy, json, sys, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nick import VERSION
from nick.compiler import compile_source
from nick.graph import serialize
from nick.printer import print_graph
from nick.runner import run
from nick.session import Session
OPEN = 'fn compute(xs: [i32]) -> i32 =\n    xs |> filter(x => x > 0) |> map(x => x * x) |> sum'
THREE = 'fn tick(count: i32) -> i32 = count + 1\nfn elapsed(t: Duration<ms>) -> Duration<ms> = t\nfn pending(count: i32) -> i32 = ?H001\n'
def eq(a, b, w=''): assert a == b, f'{w} got {a!r}, want {b!r}'
def art(s, mode='development'): r = compile_source(s, mode); assert r['ok'], r['diagnostics']; return json.loads(json.dumps(r['artifact']))      # through JSON: nothing but the stream reaches the runner
def ops(s, f, r): g = compile_source(s)['graph']; return next((n['op'], n.get('path')) for x in g['functions'] if x['name'] == f for n in x['nodes'] if n['id'] == r['at'])
class T:
    def __init__(s, source=None):
        s.s = Session()
        if source: eq(s('submit', source=source)['status'], 'published')
    def __call__(s, c, base=None, **k): return s.s.request(c, session=s.s.id, base=s.s.store.current if base is None else base, **k)
    def frozen(s): return copy.deepcopy((s.s.store.current, s.s.store.snapshot(s.s.store.current), s.s.evidence.all()))
def A01(): a = art(OPEN); eq([run(a, 'compute', v) for v in ([-4,0,2,3], [], [-1,0])], [{'status':'ok','value':v} for v in (13,0,0)])
def A02(): eq(run(art(OPEN.replace('x * x','x + 1').replace('compute','other')), 'other', [-4,0,2,3]), {'status':'ok','value':7})
def A03():
    a = art(OPEN)
    for v, op in (([46341],'mul'), ([46340,46340],'sum'), ([46340,46340,46341],'mul')): r = run(a, 'compute', v); eq((r['status'], r['code'], ops(OPEN,'compute',r)[0]), ('error','OVERFLOW',op), str(v))
def A04(): eq(run(art(OPEN), 'compute', [-2147483648,1]), {'status':'ok','value':1})
def A05(): a = art(THREE); x = run(a, 'tick', run(a, 'tick', 7)['value']); eq(x['value'], 9); r = run(a, 'tick', 2147483647); eq((r['code'], ops(THREE,'tick',r)[0]), ('OVERFLOW','add'))
def A06():
    r = compile_source(THREE.replace('-> Duration<ms>','-> Duration<s>')); eq((r['ok'], r['artifact'], [(d['code'], d['expected'], d['actual']) for d in r['diagnostics']]), (False,None,[('UNIT_MISMATCH','Duration<s>','Duration<ms>')]))
def A07():
    t = T(); r = t('submit', source=OPEN[:-3]+'summ'); d = r['diagnostics'][0]; eq((r['base'], r['draft'], r['status']), (0,'D1','blocked')); eq({k: d[k] for k in ('id','code','origin','target','span','severity','expected','actual','repairs')}, {'id':'E001','code':'UNKNOWN_STAGE','origin':'derived','target':'compute/stage/3','span':[82,86],'severity':'error','expected':['filter','map','sum','count'],'actual':'summ','repairs':['R001']})
    q = r['repairs'][0]; eq((q['id'], q['target'], q['replace'], q['requires'], q['intent_confirmed']), ('R001','compute/stage/3','sum','D1@0',False)); eq(t('explain E001')['status'], 'ok')
    eq(t('apply R001')['revision'], 1); eq(t('run', function='compute', input=[-4,0,2,3])['value'], 13); f = t.frozen()
    for b in (1, 0): eq(t('apply R001', base=b)['code'], 'STALE'); eq(t.frozen(), f)
def A08():
    for s, c in ((OPEN+' |> map(x => x)','TYPE_MISMATCH'), (OPEN.replace('x * x','x * y'),'UNBOUND_NAME'), (OPEN.replace('i32 =','i32 uses net ='),'UNSUPPORTED_SYNTAX')): r = compile_source(s); assert c in [d['code'] for d in r['diagnostics']], r; eq((r['ok'], r['artifact']), (False,None))
def A09():
    t = T(THREE); r = t('build', mode='release'); eq((r['status'], [(d['code'], d['actual']) for d in r['diagnostics']]), ('blocked',[('UNRESOLVED_HOLE','?H001')])); assert 'artifact' not in r
    eq(t('build', mode='development')['status'], 'built'); r = t('run', function='pending', input=1); eq((r['status'], r['code'], r['label']), ('unresolved','UNRESOLVED_HOLE','H001')); eq(t('run', function='tick', input=1)['value'], 2)
def A10():
    t = T(THREE); f = t.frozen(); eq(t('defer H001')['status'], 'deferred'); eq(t.frozen(), f); r = t('resolve H001 count |> sum'); eq((r['status'], r['diagnostics'][0]['code']), ('blocked','TYPE_MISMATCH')); eq(t.frozen(), f)
    eq([h['hole'] for h in t('query unresolved')['unresolved']], ['H001']); eq(t('resolve H001 count + 1')['revision'], 2); eq(t('query unresolved')['unresolved'], []); eq(t('build', mode='release')['status'], 'built'); eq(t('run', function='pending', input=4)['value'], 5)
def A11():
    for s in (OPEN, THREE):
        a = compile_source(s); p = print_graph(a['graph']); b, c = compile_source(p), compile_source(p); eq(serialize(b['graph']), serialize(a['graph'])); eq(json.dumps(b['artifact']), json.dumps(a['artifact'])); eq(b, c); eq(print_graph(b['graph']), p)
def A12():
    t = T(OPEN); p = t('plan verification'); eq((p['counts']['test'], p['missing']), (0,['compute'])); eq(t('evidence')['records'], []); eq(t('test', function='compute', input=[2,3], expected=13)['outcome'], 'pass'); eq(t('plan verification')['counts']['test'], 1)
    n = next(n['id'] for n in t.s.store.snapshot(1)['graph']['functions'][0]['nodes'] if n['op'] == 'mul'); r = t('edit', edits=[{'node':f'compute/{n}','replace':'x + 1'}]); eq((r['revision'], r['stale_evidence'], r['definitions']), (2,['V1'],{'compute':'F1'}))
    e = t('evidence'); eq((e['counts']['test'], e['counts']['stale'], e['records'][0]['outcome'], e['records'][0]['stale']), (0,1,'pass',True)); eq(t('run', function='compute', input=[2,3])['value'], 7)
def A13():
    t = T(OPEN); f = t.frozen(); n = next(n['id'] for n in t.s.store.snapshot(1)['graph']['functions'][0]['nodes'] if n['op'] == 'mul')
    r = t('edit', edits=[{'node':f'compute/{n}','replace':'x + 1'},{'node':f'compute/{n}','replace':'x + 2'}]); eq((r['status'], r['code']), ('rejected','CONFLICT')); eq(t.frozen(), f)
def B01():
    for c, w in (('>',[1,2]),('<',[-2,-1]),('>=',[0,1,2]),('<=',[-2,-1,0]),('==',[0]),('!=',[-2,-1,1,2])): eq(run(art(f'fn f(xs: [i32]) -> [i32] = xs |> filter(x => x {c} 0)'),'f',[-2,-1,0,1,2])['value'], w, c)
def B02(): a = art('fn f(xs: [i32]) -> i32 = xs |> filter(x => x != 0) |> count'); eq([run(a,'f',v)['value'] for v in ([4,0,5],[])], [2,0])
def B03(): a = art(THREE+'fn size(xs: [i32]) -> i32 = xs |> map(count => count + 1) |> count'); eq((run(a,'tick',7)['value'], run(a,'size',[1,2,3])['value']), (8,3))
def B04(): s = 'fn f(x: i32) -> i32 = -x'; a = art(s); eq(run(a,'f',5)['value'], -5); r = run(a,'f',-2147483648); eq((r['code'], ops(s,'f',r)[0]), ('OVERFLOW','neg'))
def B05():
    P = 'fn f(x: i32) -> i32 = '; eq(run(art(P+'-2147483648'),'f',0)['value'], -2147483648)
    for s in ('2147483648','1 - 2147483648'): r = compile_source(P+s); eq((r['ok'], r['artifact'], [d['code'] for d in r['diagnostics']]), (False,None,['LITERAL_RANGE']))
PART = 'fn f(xs: [i32]) -> i32 = xs |> filter(x => x > ?H001) |> sum'
def B06(): a = art(PART); eq((run(a,'f',[])['value'], run(a,'f',[1])), (0, {'status':'unresolved','code':'UNRESOLVED_HOLE','label':'H001'})); eq(run(art('fn f(x: i32) -> i32 = (x + 1) * ?H'),'f',2147483647)['code'], 'OVERFLOW')
def B07(): r = compile_source(PART,'release'); eq((r['ok'], r['artifact'], [(d['code'], d['actual'], d['expected'], d['span']) for d in r['diagnostics']]), (False,None,[('UNRESOLVED_HOLE','?H001','i32',[47,52])]))
def B08():
    t = T(PART); q = t('query unresolved')['unresolved'][0]; eq((q['expected'], q['inputs']), ('i32', {'xs':'[i32]','x':'i32'})); f = t.frozen(); eq(t('resolve H001 ?H002')['status'], 'blocked'); eq(t('resolve H001 xs')['diagnostics'][0]['code'], 'TYPE_MISMATCH'); eq(t.frozen(), f)
    eq(t('resolve H001 0 - ?H002')['unresolved'], ['H002']); eq(t('resolve H002 1')['status'], 'published'); eq(t('run', function='f', input=[-1,0,5])['value'], 5); eq(t('build', mode='release')['status'], 'built')
    t = T('fn g(x: i32) -> i32 = 10 - ?H * 2'); eq(t('resolve H x + 1')['status'], 'published'); eq(t('run', function='g', input=1)['value'], 6, 'the replacement keeps its own meaning')
    t = T('fn g(xs: [i32]) -> i32 = ?S |> map(y => ?B) |> count'); eq([(h['hole'], h['expected'], h['inputs']) for h in t('query unresolved')['unresolved']], [('S','[i32]',{'xs':'[i32]'}),('B','i32',{'xs':'[i32]','y':'i32'})]); eq(t('resolve S xs |> filter(x => x < 0)')['status'], 'published'); eq(t('resolve B y')['status'], 'published'); eq(t('run', function='g', input=[-1,2,-3])['value'], 2)
def X1_requests():
    t = T(THREE); f = t.frozen(); s = t.s
    eq([s.request('query unresolved', base=1)['code'], s.request('query unresolved', session=s.id)['code'], s.request('query unresolved', session='x', base=1)['code'], t('query unresolved', base=0)['code'], t('apply R009')['code'], t('explain E009')['code'], t('defer H9')['code'], t('dance')['code'], t('')['code'], t('inspect generated_source', draft='D7')['code']], ['MISSING_REFERENCE','MISSING_REFERENCE','FOREIGN_REFERENCE','STALE']+['UNKNOWN_REFERENCE']*3+['UNKNOWN_COMMAND']*2+['UNKNOWN_REFERENCE'])
    for x in ('count + 1 fn evil(x: i32) -> i32 = x', '?H2', '', 'count)', 'count |> summ fn evil(x: i32) -> i32 = x'): eq(t('resolve H001 '+x)['status'], 'blocked', x); eq(t.frozen(), f)
def X2_repairs():
    t = T(); r = t('submit', source=OPEN.replace('map(','mapp(')[:-3]+'summ'); eq([q['id'] for q in r['repairs']], ['R001','R002']); eq(t('apply R001')['status'], 'blocked'); eq(t('apply R001 R001')['code'], 'CONFLICT'); eq(t.s.store.current, 0); eq(t('apply R001 R002')['revision'], 1); eq(t('submit', source=OPEN[:-3]+'avg')['repairs'], [])
    t = T(THREE); r = t('resolve H001 (count |> summ)'); eq((r['status'], len(r['repairs'])), ('blocked',1)); eq(t('inspect generated_source', draft=r['draft'])['kind'], 'draft')
def X3_edits_keep_meaning():
    t = T('fn f(x: i32) -> i32 = (x + 1) * x'); g = t.s.store.snapshot(1)['graph']['functions'][0]['nodes']; n = [k['id'] for k in g if k['op'] == 'name'][-1]; eq(t('edit', edits=[{'node':'f/'+n,'replace':'x + 2'}])['status'], 'published'); eq(t('run', function='f', input=3)['value'], 20)
    root = t.s.store.snapshot(2)['graph']['functions'][0]['root']; eq(t('edit', edits=[{'node':'f/'+root,'replace':'x - 1'},{'node':'f/n1','replace':'x'}])['code'], 'CONFLICT'); eq(t('edit', edits=[{'node':'f/'+root,'replace':'x - 1'}])['status'], 'published'); eq(t('run', function='f', input=3)['value'], 2)
def X4_proposals():
    t = T('fn f(x: i32) -> i32 = x'); eq(t('propose', target='f', statement='x is a speed', contract=True, by='advisor')['proposal'], 'P001'); eq(t('build', mode='release')['status'], 'blocked'); eq(t('build', mode='development')['status'], 'built'); eq(t('accept P001', by='owner')['status'], 'accepted'); eq(t('build', mode='release')['status'], 'built'); eq(t('evidence')['counts']['test'], 0)
def X5_every_blocker():
    s = THREE.replace('count + 1','cnt + 1'); eq([d['code'] for d in compile_source(s,'release')['diagnostics']], ['UNBOUND_NAME','UNRESOLVED_HOLE']); r = compile_source(s); eq(([d['code'] for d in r['diagnostics']], r['graph'], r['artifact']), (['UNBOUND_NAME'],None,None))
def X6_deep_programs():
    s = 'fn f(x: i32) -> i32 = x'+' + 1'*20000; r = compile_source(s); eq(run(r['artifact'],'f',1)['value'], 20001); eq(compile_source(print_graph(r['graph']))['artifact'], r['artifact']); eq(compile_source('fn f(x: i32) -> i32 = '+'(1 - '*5000+'x'+')'*5000)['ok'], True)
def X7_malformed_requests():
    t = T(THREE); f = t.frozen()
    for c, k in ((None,{}), ('submit',{}), ('submit',{'source':5}), ('submit',{'source':'','x':1}), ('edit',{'edits':[3]}), ('edit',{'edits':[]}), ('build',{'mode':'fast'})): eq(t(c, **k)['code'], 'BAD_REQUEST', str((c, k)))
    eq(t.frozen(), f)
def X8_runner_limits():
    v = {'count':5,'unit':'ms'}; r = run(art(THREE),'elapsed',v); eq(r['value'], v); assert r['value'] is not v; eq(run(art(THREE),'elapsed',{'count':5,'unit':'s'})['code'], 'BAD_INPUT')
    class Full(list):
        def __getitem__(s, i): raise MemoryError
    a = art(THREE); a['functions']['tick']['code'] = Full(a['functions']['tick']['code']); eq(run(a,'tick',1)['code'], 'RESOURCE_EXHAUSTED')
bad = 0; print('nick', VERSION)
for k, f in [(k, f) for k, f in list(globals().items()) if k[0] in 'ABX' and k[1:2].isdigit()]:
    try: f(); print(f'{k:24} pass')
    except Exception: bad += 1; print(f'{k:24} FAIL\n{traceback.format_exc(limit=-2)}')
sys.exit(bool(bad))
