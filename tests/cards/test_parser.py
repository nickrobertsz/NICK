from trees import eq, codes
from nick.parser import parse_module, parse_expression
from nick.model import SourceError
SRC = 'fn compute(xs: [i32]) -> i32 =\n    xs |> filter(x => x > 0) |> map(x => x * x) |> sum'
m, d = parse_module(SRC); eq(d, []); f = m['functions'][0]
eq((f['name'], f['param'], f['param_type'], f['return_type'], f['name_span'], f['param_span'], f['return_span'], f['span']), ('compute','xs','[i32]','i32',[3,10],[11,13],[25,28],[0,len(SRC)]))
b = f['body']; eq((b['op'], b['path'], b['span']), ('sum','compute/stage/3',[35,len(SRC)]))
mp = b['source']; eq((mp['op'], mp['var'], mp['path'], SRC[slice(*mp['var_span'])], SRC[slice(*mp['span'])]), ('map','x','compute/stage/2','x','xs |> filter(x => x > 0) |> map(x => x * x)'))
eq((mp['body']['op'], SRC[slice(*mp['body']['span'])]), ('mul','x * x'))
fl = mp['source']; eq((fl['op'], fl['left']['name'], fl['right']['value'], fl['path'], fl['source']['name']), ('filter','x',0,'compute/stage/1','xs'))
def strip(n): return {k: strip(v) if isinstance(v, dict) else v for k, v in n.items() if not k.endswith('span')}
def e(s): return strip(parse_expression(s))
def sh(n): return n.get('name', n.get('value')) if n['op'] in ('name','int') else (n['op'], sh(n['left']), sh(n['right']))
eq(sh(e('a - b - c * 2 * d + 1')), ('add',('sub',('sub','a','b'),('mul',('mul','c',2),'d')),1))
eq(sh(e('a - (b - c)')), ('sub','a',('sub','b','c')))
eq(sh(e('((a + b)) * c')), ('mul',('add','a','b'),'c'))
s = '(a + b) * (c)'; n = parse_expression(s); eq((n['span'], n['left']['span']), ([0,len(s)],[1,6]), 'spans with parentheses')
s = '(a |> sum) + 1 |> sum'; n = parse_expression(s); eq((n['op'], n['span'], n['source']['span'], n['source']['left']['path'], n['path']), ('sum',[0,21],[0,14],'expr/stage/1','expr/stage/2'))
n = parse_expression('a |> map(x => (a |> sum) + (a |> map(y => y) |> sum)) |> sum'); eq(n['path'], 'expr/stage/2'); q = n['source']; eq(q['path'], 'expr/stage/1')
eq((q['body']['left']['path'], q['body']['right']['source']['path'], q['body']['right']['path']), ('expr/stage/1/stage/1','expr/stage/1/stage/2','expr/stage/1/stage/3'))
m, d = parse_module('fn elapsed(t: Duration<ms>) -> Duration<us> = t fn p(s: i32) -> [i32] = ? H1'); eq(d, [])
eq([(f['param_type'], f['return_type'], f['body']['op']) for f in m['functions']], [('Duration<ms>','Duration<us>','name'),('i32','[i32]','hole')]); eq(m['functions'][1]['body']['label'], 'H1')
B = SRC[:-3]+'summ'; m, d = parse_module(B); eq(codes(d), [('UNKNOWN_STAGE','compute/stage/3',[82,86])]); eq((d[0]['expected'], d[0]['actual'], m['functions'][0]['body']['op'], m['functions'][0]['body']['name']), (['filter','map','sum','count'],'summ','unknown','summ'))
P = 'fn f(x: i32) -> i32 = '
m, d = parse_module(P+'x |> mapp(y => (y)) |> avg |> sum'); eq([(q['target'], q['actual']) for q in d], [('f/stage/1','mapp'),('f/stage/2','avg')]); eq(m['functions'][0]['body']['op'], 'sum')
def bad(s, at=None, n=1):
    m, d = parse_module(s); eq((m, len(d), d[-1]['code'] if d else None), (None, n, 'UNSUPPORTED_SYNTAX'), s)
    if at is not None: eq(d[-1]['span'], at, s)
for s in ('', '  ', 'x', 'fn f(x: i32) -> i32 =', P+'x +', P+'x y', P+'(x', P+'x)', P+'f(x)', P+'x |> fn', P+'x |> map(x)', P+'x |> filter(y => y)', P+'x |> map(y => y |> sum)', P+'x |> sum()', P+'x + ?', P+'x - ', P+'-', P+'x |> count()', P+'x |> filter(y => y > 1 > 2)', P+'x |> filter(y => y = 1)', P+'x |> filter(y => y => 1)', P+'x == 1', P+'?', P+'?map', P+'x > 1',
          'fn f() -> i32 = 1', 'fn f(x: i64) -> i32 = 1', 'fn f(x: [[i32]]) -> i32 = 1', 'fn f(x: Duration<h>) -> i32 = 1', 'fn map(x: i32) -> i32 = 1', 'fn f(x: i32) -> i32 uses net = x', 'fn f(x: i32, y: i32) -> i32 = x', 'fn f(x: i32) i32 = x', P+'x |> foo(y'): 
    bad(s, n=2 if 'foo' in s else 1)
bad('fn f(x: i32) -> i32 uses net = x', [20, 24]); bad(P+'x $ 1', [24, 25])
m, d = parse_module(P+'9999999999'); eq((m, d[0]['code']), (None, 'LITERAL_RANGE'))
for s in ('a b', 'x |> summ', '?', '', 'count + 1 fn g(x: i32) -> i32 = x'):
    try: parse_expression(s)
    except SourceError: pass
    else: raise AssertionError('no SourceError for '+s)
for c, w in (('>','gt'),('<','lt'),('>=','ge'),('<=','le'),('==','eq'),('!=','ne')): n = parse_expression(f'xs |> filter(x => x {c} -1) |> count'); eq((n['op'], n['path'], n['source']['cmp'], n['source']['right']['value']), ('count','expr/stage/2',w,-1))
n = parse_expression('-x * 2'); eq((n['op'], n['left']['op'], n['left']['span'], n['left']['operand']['span']), ('mul','neg',[0,2],[1,2]))
eq([parse_expression(s)['op'] for s in ('-3','-(3)','--3','-?H','(?H)')], ['int','neg','neg','neg','hole']); eq((parse_expression('- 3')['value'], parse_expression('- 3')['span'], parse_expression('-2147483648')['value'], parse_expression('--2147483648')['operand']['value']), (-3,[0,3],-2147483648,-2147483648))
for s in ('2147483648', '1 - 2147483648', '-(2147483648)', '-2147483649'):
    m, d = parse_module(P+s); eq((m, d[0]['code'], d[0]['target']), (None,'LITERAL_RANGE','module'), s)
eq(parse_expression('count + 1')['left']['name'], 'count'); eq(parse_module('fn count(count: i32) -> i32 = count')[1], [])
n = parse_expression('?A |> filter(x => x > ?B + 1)'); eq((n['source']['label'], n['source']['span'], n['right']['left']['label'], n['right']['left']['span']), ('A',[0,2],'B',[22,24]))
m, d = parse_module('fn f(t: Duration<ms>)->Duration<ms>=t'); eq((d, m['functions'][0]['return_type'], m['functions'][0]['return_span'], m['functions'][0]['body']['span']), ([],'Duration<ms>',[23,35],[36,37]))
