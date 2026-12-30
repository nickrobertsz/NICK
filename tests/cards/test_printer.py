from trees import *
from nick.printer import print_graph
eq(print_graph(gcompute()), 'fn compute(xs: [i32]) -> i32 =\n    xs |> filter(x => x > 0) |> map(x => x * x) |> sum\n')
x = ('name',[],{'binding':'param'},{'name':'x'},'i32'); o = ('int',[],{'value':7},{},'i32')
def e(*n, t='i32'): return print_graph(g(gf('f',t,'i32',list(n)))).split('\n    ')[1].strip()
def b(op, l, r): return (op,[l,r],{},{},'i32')
eq(e(x,o,b('sub','n1','n2'),o,b('sub','n3','n4')), 'x - 7 - 7'); eq(e(x,o,o,b('sub','n2','n3'),b('sub','n1','n4')), 'x - (7 - 7)')
eq(e(x,o,b('add','n1','n2'),o,b('mul','n3','n4')), '(x + 7) * 7'); eq(e(x,o,o,b('mul','n2','n3'),b('mul','n1','n4')), 'x * (7 * 7)'); eq(e(x,o,b('mul','n1','n2'),o,b('add','n3','n4')), 'x * 7 + 7'); eq(e(x,o,o,b('mul','n2','n3'),b('add','n1','n4')), 'x + 7 * 7')
L = '[i32]'; xs = ('name',[],{'binding':'param'},{'name':'xs'},L)
eq(e(xs,('sum',['n1'],{'path':'f/stage/1'},{},'i32'),o,b('add','n2','n3'),t=L), '(xs |> sum) + 7')
eq(e(xs,xs,('sum',['n2'],{'path':'f/stage/1/stage/1'},{},'i32'),('map',['n1','n3'],{'path':'f/stage/1'},{'var':'y'},L),t=L), 'xs |> map(y => (xs |> sum))')
eq(e(xs,xs,('sum',['n2'],{'path':'f/stage/1/stage/1'},{},'i32'),o,b('add','n3','n4'),o,('filter',['n1','n5','n6'],{'path':'f/stage/1'},{'var':'y'},L),t=L), 'xs |> filter(y => (xs |> sum) + 7 > 7)')
eq(print_graph(g(gf('p','i32','i32',[('hole',[],{'label':'H1'},{},'i32')],'c'), gf('q','Duration<ms>','Duration<ms>',[x]))), 'fn p(c: i32) -> i32 =\n    ?H1\n\nfn q(x: Duration<ms>) -> Duration<ms> =\n    x\n')
