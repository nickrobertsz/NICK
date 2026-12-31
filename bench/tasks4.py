"""Authoring test 4: the same small job inside a module of 4 and of 12 functions, written before the first run. Every function of the module is checked afterwards, so a lost or damaged neighbour counts as a failure."""
from tasks import L, N, O, S, WRITE
P = {t['id']: t for t in WRITE}
NEAR = ['w01', 'w07', 'w12']; FAR = NEAR + ['w03', 'w05', 'w10', 'w11', 'w13', 'w15', 'w16', 'w19']


def module(size, name, sig, body, wrong=()):
    """The function in question stands in the middle; `wrong` are (task id, right text, typo) in its neighbours."""
    o = []
    for i in (NEAR if size == 4 else FAR):
        b = P[i]['ref']
        for w, a, z in wrong:
            if w == i: assert a in b; b = b.replace(a, z, 1)
        o.append(f"fn {P[i]['sig']} = {b}")
    o.insert(len(o)//2, f'fn {name}{sig} = {body}'); return '\n'.join(o)


def task(id, kind, size, name, sig, body, new, text, py, wrong=(), ref=None):
    ids = NEAR if size == 4 else FAR
    return {'id': f'{id}-{size}', 'kind': kind, 'size': size, 'name': name, 'sig': name+sig, 'text': text, 'source': module(size, name, sig, body, wrong), 'ref': ref or module(size, name, sig, new),
            'py': py, 'inputs': L, 'checks': [(name, L, py)]+[(P[i]['name'], P[i]['inputs'], P[i]['py']) for i in ids]}


TASKS = []
for n in (4, 12):
    TASKS += [
        task('c01', 'change', n, 'readings', O, 'xs |> filter(x => x >= 10)', 'xs |> filter(x => x >= 7)', 'Change `readings`: it must keep the elements that are at least 7.', lambda xs: [x for x in xs if x >= 7]),
        task('c02', 'change', n, 'score', S, 'xs |> filter(x => x > 0) |> sum', 'xs |> filter(x => x > 0) |> map(x => x * 3) |> sum', 'Change `score`: every positive element must count three times in the total.', lambda xs: 3*sum(x for x in xs if x > 0)),
        task('c03', 'change', n, 'hits', S, 'xs |> filter(x => x > 2) |> sum', 'xs |> filter(x => x > 2) |> count', 'Change `hits`: it must return how many elements are greater than 2, not their sum.', lambda xs: sum(x > 2 for x in xs)),
        task('c04', 'change', n, 'window', O, 'xs |> filter(x => x > 0)', 'xs |> filter(x => x > 0) |> filter(x => x < 10)', 'Change `window`: it must keep only the positive elements that are less than 10.', lambda xs: [x for x in xs if 0 < x < 10]),
        task('c05', 'change', n, 'rest', S, '50 - (xs |> sum)', '80 - (xs |> sum)', 'Change `rest`: it must start from 80, not from 50.', lambda xs: 80-sum(xs)),
        task('c06', 'change', n, 'shifted', O, 'xs |> map(x => x - 1)', 'xs |> map(x => x - 1) |> filter(x => x != 0)', 'Change `shifted`: after the subtraction, remove the elements that are 0.', lambda xs: [x-1 for x in xs if x != 1]),
        task('r01', 'repair', n, 'total', S, 'xs |> map(x => x * 4) |> summ', '', '', lambda xs: 4*sum(xs), ref='apply R001'),
        task('r02', 'repair', n, 'both', S, 'xs |> filte(x => x > 0) |> mapp(x => x + 1) |> sum', '', '', lambda xs: sum(x+1 for x in xs if x > 0), ref='apply R001 R002'),
        task('r03', 'repair', n, 'plain', S, 'xs |> sum', '', '', sum, [('w12', 'map', 'mapp')], 'apply R001'),
        task('r04', 'repair', n, 'size', S, 'xs |> coun', '', '', len, [('w07', 'filter', 'filte'), ('w12', 'map', 'mapp')], 'apply R001 R002 R003'),
    ]
