"""Random programs against an evaluator, an evaluation-order counter and a grammar recognizer written separately from the compiler: python3 tests/differential.py [PROGRAMS] [SEED]"""
import json, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nick.compiler import compile_source
from nick.graph import serialize
from nick.parser import parse_module
from nick.printer import print_graph
from nick.runner import run
N = int(sys.argv[1]) if len(sys.argv) > 1 else 3000; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1; R = random.Random(seed)
LO, HI = -2**31, 2**31-1; NUM = [0,1,2,3,7,46340,46341,65536,HI-1,HI]
class Over(Exception): pass
class Unres(Exception): pass
CMP = {'>':lambda a,b: a > b,'<':lambda a,b: a < b,'>=':lambda a,b: not a < b,'<=':lambda a,b: not a > b,'==':lambda a,b: a == b,'!=':lambda a,b: not a == b}; HOLES = [0]
# trees: ('int',v) ('var',name) (op,l,r) ('filter',src,v,l,r,cmp) ('map',src,v,b) ('sum',src) ('count',src) ('neg',t) ('hole',label)
def scalar(d, sc, xs):
    c = R.random()
    if R.random() < .01: HOLES[0] += 1; return ('hole', f'H{HOLES[0]}')
    if R.random() < .06: return ('int', R.choice((LO,-1,-R.randrange(1,9))))
    if R.random() < .06: return ('neg', scalar(d-1,sc,xs))
    if d <= 0 or c < .3: return ('var', R.choice(sc)) if sc and R.random() < .6 else ('int', R.choice(NUM) if R.random() < .5 else R.randrange(5))
    if c < .85 or not xs: return (R.choice(('add','sub','mul')), scalar(d-1,sc,xs), scalar(d-1,sc,xs))
    return (R.choice(('sum','count')), vec(d-1,sc,xs))
def vec(d, sc, xs):
    if R.random() < .01: HOLES[0] += 1; return ('hole', f'H{HOLES[0]}')
    if d <= 0 or R.random() < .25: return ('var', xs)
    v = R.choice([n for n in ('x','y','z','s','ms','us','_q','x1','a','count') if n not in sc and n != xs] or ['deep'+str(len(sc))]); src = vec(d-1,sc,xs); q = sc+[v]
    return ('filter',src,v,scalar(d-2,q,xs),scalar(d-2,q,xs),R.choice(list(CMP))) if R.random() < .5 else ('map',src,v,scalar(d-2,q,xs))
def w(): return R.choice(('','',' ',' ','\n','\t ','\r\n'))
def show(t, lv):
    k = t[0]; my = {'int':3,'var':3,'hole':3,'neg':3,'mul':2,'add':1,'sub':1}.get(k,0)
    if k == 'hole': s = '?'+w()+t[1]
    elif k == 'neg': s = '-'+w()+show(t[1],4 if t[1][0] == 'int' and t[1][1] >= 0 else 3)
    elif k == 'int' and t[1] < 0: s = '-'+w()+str(-t[1])
    elif k in ('int','var'): s = ('0'*R.randrange(3) if k == 'int' and R.random() < .1 else '')+str(t[1])
    elif my: s = show(t[1],my)+w()+{'mul':'*','add':'+','sub':'-'}[k]+w()+show(t[2],my+1)
    else: s = show(t[1],0)+w()+'|>'+w()+(k if k in ('sum','count') else f'{k}{w()}({w()}{t[2]}{w()}=>{w()}'+(show(t[3],1)+w()+t[5]+w()+show(t[4],1) if k == 'filter' else show(t[3],1))+w()+')')
    return f'({w()}{s}{w()})' if my < lv or R.random() < .08 else s
def ids(t, tab):
    for a in t[1:]:
        if isinstance(a, tuple): ids(a, tab)
    tab[id(t)] = f'n{len(tab)+1}'
def ck(v, t):
    if not LO <= v <= HI: raise Over(id(t))
    return v
def ev(t, env):
    k = t[0]
    if k == 'int': return t[1]
    if k == 'var': return env[t[1]]
    if k == 'hole': raise Unres(t[1])
    if k == 'neg': return ck(-ev(t[1],env), t)
    if k in ('add','sub','mul'): a = ev(t[1],env); b = ev(t[2],env); return ck(a+b if k == 'add' else a-b if k == 'sub' else a*b, t)
    src = ev(t[1],env)
    if k == 'count': return sum(1 for _ in src)
    if k == 'sum':
        n = 0
        for v in src: n = ck(n+v, t)
        return n
    return [ev(t[3],{**env,t[2]:v}) for v in src] if k == 'map' else [v for v in src if CMP[t[5]](ev(t[3],{**env,t[2]:v}), ev(t[4],{**env,t[2]:v}))]
def fresh(t): return (t[0], *[fresh(a) if isinstance(a, tuple) else a for a in t[1:]])
TOK = re.compile(r'[ \t\r\n]+|(\|>|->|=>|>=|<=|==|!=|[A-Za-z_][A-Za-z0-9_]*|[0-9]+|[()\[\]<>:=+*?-])'); RW = {'fn','i32','Duration','filter','map','sum'}
G = {'module':[['function'],['function','module']],'function':[['"fn"','id','"("','id','":"','type','")"','"->"','type','"="','body']],'type':[['"i32"'],['"["','"i32"','"]"'],['"Duration"','"<"','unit','">"']],'unit':[['"s"'],['"ms"'],['"us"']],'body':[['expr']],
     'expr':[['total','stages']],'stages':[[],['"|>"','stage','stages']],'stage':[['"filter"','"("','id','"=>"','total','cmp','total','")"'],['"map"','"("','id','"=>"','total','")"'],['"sum"'],['"count"']],'cmp':[[f'"{c}"'] for c in CMP],
     'total':[['product','more']],'more':[[],['"+"','product','more'],['"-"','product','more']],'product':[['atom','times']],'times':[[],['"*"','atom','times']],'atom':[['id'],['int'],['"-"','atom'],['"-"','least'],['"?"','id'],['"("','expr','")"']]}
def accepts(s):
    s = re.sub(r'(Duration[ \t\r\n]*<[ \t\r\n]*(?:s|ms|us)[ \t\r\n]*>)=', r'\1 =', s)
    toks = []; i = 0
    while i < len(s):
        m = TOK.match(s, i)
        if not m: return False
        if m[1]: toks.append(m[1])
        if m[1] and m[1][0] in '0123456789' and int(m[1]) > HI+1: return False
        i = m.end()
    memo = {}
    def ends(sym, i):
        if (sym, i) in memo: return memo[sym, i]
        t = toks[i] if i < len(toks) else ''
        if sym[0] == '"': r = {i+1} if t == sym[1:-1] else set()
        elif sym == 'id': r = {i+1} if t and (t[0].isalpha() or t[0] == '_') and t not in RW else set()
        elif sym == 'int': r = {i+1} if t and t[0].isdigit() and int(t) <= HI else set()
        elif sym == 'least': r = {i+1} if t and t[0].isdigit() and int(t) == HI+1 else set()
        else:
            r = set()
            for alt in G[sym]:
                at = {i}
                for x in alt: at = {e for a in at for e in ends(x, a)}
                r |= at
        memo[sym, i] = r; return r
    return len(toks) in ends('module', 0)
stat = {'value':0,'overflow':0,'hole reached':0,'accepted mutants':0,'refused mutants':0}
sys.setrecursionlimit(20000)
for n in range(N):
    isv = R.random() < .4; lst = R.random() < .8; t = fresh((vec if isv and lst else scalar)(R.randrange(1,7), [] if lst else ['n'], 'xs' if lst else None)); isv = t[0] in ('filter','map') or t == ('var','xs') or (t[0] == 'hole' and isv and lst)
    src = f"fn{R.choice((' ',chr(10)))}f{w()}({w()}{'xs' if lst else 'n'}{w()}:{w()}{'[i32]' if lst else 'i32'}{w()}){w()}->{w()}{'[i32]' if isv else 'i32'}{w()}={w()}{show(t,0)}{w()}"
    hole = '?' in src; z = compile_source(src, 'release'); assert z['ok'] == (not hole) and all(d['code'] == 'UNRESOLVED_HOLE' for d in z['diagnostics']), (src, z['diagnostics']); r = compile_source(src); assert r['ok'], (src, r['diagnostics']); art = json.loads(json.dumps(r['artifact'])); tab = {}; ids(t, tab)
    p = print_graph(r['graph']); q = compile_source(p); assert q['ok'] and serialize(q['graph']) == serialize(r['graph']) and q['artifact'] == r['artifact'], (src, p)
    for _ in range(4):
        v = [R.choice(NUM+[LO,-1,-5]) if R.random() < .3 else R.randrange(-9,10) for _ in range(R.randrange(6))] if lst else R.choice(NUM+[LO,-1])
        try: want = {'status':'ok','value':ev(t,{'xs' if lst else 'n':v})}; stat['value'] += 1
        except Over as e: want = {'status':'error','code':'OVERFLOW','at':tab[e.args[0]]}; stat['overflow'] += 1
        except Unres as e: want = {'status':'unresolved','code':'UNRESOLVED_HOLE','label':e.args[0]}; stat['hole reached'] += 1
        got = run(art,'f',v); assert got == want, (src, v, got, want)
    for _ in range(3):
        parts = [x for x in re.split(r'(\W)', src) if x]; i = R.randrange(len(parts)); c = R.random()
        if c < .4: del parts[i]
        elif c < .7: parts.insert(i, R.choice(('(',')','+','|>','sum','x','7','>','=>','?','fn',' ','é','|','map','i32','99999999999','-','<','>=','<=','==','!=','count','2147483648','=','?H')))
        else: j = R.randrange(len(parts)); parts[i], parts[j] = parts[j], parts[i]
        m = ''.join(parts); mod, d = parse_module(m); a = accepts(m); assert (mod is not None and not d) == a or (d and d[0]['code'] == 'UNKNOWN_STAGE' and not a), (m, d, a); stat['accepted mutants' if a else 'refused mutants'] += 1
        z = compile_source(m); assert z['ok'] <= a and (z['artifact'] is None) == (not z['ok']); b = m.encode()
        for x in z['diagnostics']: assert 0 <= x['span'][0] <= x['span'][1] <= len(b), (m, x)
print(f'{N} programs, seed {seed}: all agree', stat)
