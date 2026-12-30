"""Tasks of the authoring test. `ref` proves that the task can be written in NICK; `py` computes the hidden expectations. Neither is shown to the model."""
L = [[], [1], [-3], [5, -2, 7, 0], [10, 11, 9, 10, -10], [100, 3, 3, -50, 20, 4], [-1, -2, -3], [2, 4, 6, 8, 1]]
N = [0, 1, -1, 7, -12, 100, 2, 3]


def t(id, sig, text, ref, py, inputs=None):
    return {'id': id, 'kind': 'write', 'name': sig.split('(')[0], 'sig': sig, 'text': text, 'ref': ref, 'py': py, 'inputs': inputs or (L if '[i32])' in sig else N)}


I, S, O = '(n: i32) -> i32', '(xs: [i32]) -> i32', '(xs: [i32]) -> [i32]'
WRITE = [
    t('w01', 'triple_plus' + I, 'Return three times n, plus 4.', 'n * 3 + 4', lambda n: 3*n+4),
    t('w02', 'negate' + I, 'Return n with the opposite sign.', '0 - n', lambda n: -n),
    t('w03', 'poly' + I, 'Return n squared minus five times n plus 6.', 'n * n - 5 * n + 6', lambda n: n*n-5*n+6),
    t('w04', 'cube_next' + I, 'Add 1 to n, then return the cube of that.', '(n + 1) * (n + 1) * (n + 1)', lambda n: (n+1)**3),
    t('w05', 'below' + O, 'Keep the elements that are less than 5, in order.', 'xs |> filter(x => 5 > x)', lambda xs: [x for x in xs if x < 5]),
    t('w06', 'at_least' + O, 'Keep the elements that are greater than or equal to 10, in order.', 'xs |> filter(x => x > 9)', lambda xs: [x for x in xs if x >= 10]),
    t('w07', 'between' + O, 'Keep the elements that are greater than 2 and less than 10, in order.', 'xs |> filter(x => x > 2) |> filter(x => 10 > x)', lambda xs: [x for x in xs if 2 < x < 10]),
    t('w08', 'flip' + O, 'Replace every element by its negative.', 'xs |> map(x => 0 - x)', lambda xs: [-x for x in xs]),
    t('w09', 'count_all' + S, 'Return how many elements the list has.', 'xs |> map(x => 1) |> sum', len),
    t('w10', 'count_positive' + S, 'Return how many elements are greater than 0.', 'xs |> filter(x => x > 0) |> map(x => 1) |> sum', lambda xs: sum(x > 0 for x in xs)),
    t('w11', 'sum_cubes' + S, 'Return the sum of the cubes of all elements.', 'xs |> map(x => x * x * x) |> sum', lambda xs: sum(x**3 for x in xs)),
    t('w12', 'double_big' + O, 'Double every element, then keep the doubled values that are greater than 10.', 'xs |> map(x => x * 2) |> filter(x => x > 10)', lambda xs: [2*x for x in xs if 2*x > 10]),
    t('w13', 'big_double' + O, 'Keep the elements greater than 3, then double them.', 'xs |> filter(x => x > 3) |> map(x => x * 2)', lambda xs: [2*x for x in xs if x > 3]),
    t('w14', 'negative_total' + S, 'Return the sum of the negative elements only.', 'xs |> filter(x => 0 > x) |> sum', lambda xs: sum(x for x in xs if x < 0)),
    t('w15', 'twice_total' + S, 'Return 1 plus twice the sum of the list.', '1 + 2 * (xs |> sum)', lambda xs: 1+2*sum(xs)),
    t('w16', 'add_total' + O, 'Add the sum of the whole list to every element.', 'xs |> map(x => x + (xs |> sum))', lambda xs: [x+sum(xs) for x in xs]),
    t('w17', 'count_three' + S, 'Return how many elements are equal to 3.', 'xs |> filter(x => x > 2) |> filter(x => 4 > x) |> map(x => 1) |> sum', lambda xs: xs.count(3)),
    t('w18', 'pos_minus_neg' + S, 'Return the sum of the positive elements minus the sum of the negative elements.', '(xs |> filter(x => x > 0) |> sum) - (xs |> filter(x => 0 > x) |> sum)', lambda xs: sum(map(abs, xs))),
    t('w19', 'square_over' + O, 'Keep the elements whose square is greater than 20.', 'xs |> filter(x => x * x > 20)', lambda xs: [x for x in xs if x*x > 20]),
    t('w20', 'above_total' + O, 'Keep the elements that are greater than the sum of the whole list.', 'xs |> filter(x => x > (xs |> sum))', lambda xs: [x for x in xs if x > sum(xs)]),
]


def r(id, name, broken, py, inputs, change):
    return {'id': id, 'kind': 'repair', 'name': name, 'source': broken, 'ref': change, 'py': py, 'inputs': inputs}


REPAIR = [
    r('r01', 'total', 'fn total(xs: [i32]) -> i32 = xs |> map(x => x * 4) |> summ', lambda xs: 4*sum(xs), L, 'apply R001'),
    r('r02', 'keep', 'fn keep(xs: [i32]) -> [i32] = xs |> fliter(x => x > 1)', lambda xs: [x for x in xs if x > 1], L, 'fn keep(xs: [i32]) -> [i32] = xs |> filter(x => x > 1)'),
    r('r03', 'both', 'fn both(xs: [i32]) -> i32 = xs |> filte(x => x > 0) |> mapp(x => x + 1) |> sum', lambda xs: sum(x+1 for x in xs if x > 0), L, 'apply R001 R002'),
    r('r04', 'shift', 'fn shift(xs: [i32]) -> [i32] = xs |> map(x => y + 3)', lambda xs: [x+3 for x in xs], L, 'fn shift(xs: [i32]) -> [i32] = xs |> map(x => x + 3)'),
    r('r05', 'grow', 'fn grow(xs: [i32]) -> [i32] = xs |> map(xs => xs * 5)', lambda xs: [x*5 for x in xs], L, 'fn grow(xs: [i32]) -> [i32] = xs |> map(x => x * 5)'),
    r('r06', 'amount', 'fn amount(xs: [i32]) -> [i32] = xs |> filter(x => x > 2) |> sum', lambda xs: sum(x for x in xs if x > 2), L, 'fn amount(xs: [i32]) -> i32 = xs |> filter(x => x > 2) |> sum'),
]
REPAIR[5]['note'] = 'The function must return the total as one number.'


def d(id, sig, text): return {'id': id, 'kind': 'defer', 'name': sig.split('(')[0], 'sig': sig, 'text': text, 'ref': '?H001'}


DEFER = [
    d('d01', 'discount' + I, 'Return the price n after the discount. The discount rule has not been decided yet.'),
    d('d02', 'alarm' + O, 'Keep the readings above the alarm limit. The owner has not told us the limit yet.'),
    d('d03', 'score' + S, 'Compute the score of the list. The formula is still being discussed.'),
    d('d04', 'to_seconds(t: Duration<ms>) -> Duration<s>', 'Convert the duration to seconds. How fractions of a second are rounded is still undecided.'),
]
TASKS = WRITE + REPAIR + DEFER
