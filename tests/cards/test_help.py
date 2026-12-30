from nick.compiler import compile_source
from nick.help import advise

CASES = [
    ('xs |> filter(x => x < 5)', '5 > ...'), ('xs |> filter(x => x <= 5)', '6 > ...'), ('xs |> filter(x => x >= 5)', '... > 4'), ('xs |> filter(x => x >= 0)', 'a > b - 1'),
    ('xs |> filter(x => 3 <= x)', '3 <= a is written a > 2'), ('xs |> filter(x => 3 < x)', 'a > 3'), ('xs |> filter(x => 0 <= x)', 'a > 0 - 1'), ('[3, 4]', 'no list literal'),
    ('xs |> filter(x => x > xs |> sum)', 'own brackets'), ('xs |> sum - 1', 'own brackets'), ('(xs |> map(x => x)) |> sum + (xs |> sum)', 'own brackets'),
    ('xs |> filter(x => x == 5)', 'two filters'), ('xs |> filter(x => x != 5)', 'no "not"'), ('xs |> map(x => -x)', '0 - x'), ('xs |> map(x => x * -1)', '0 - x'),
    ('xs |> map(x => x > 3)', 'only as filter'), ('xs |> map(x => (x > 3))', 'only as filter'), ('xs |> map(x => x == 3 ? 1 : 0)', 'only as filter'), ('xs |> map(x => x >= 3)', 'only as filter'),
    ('xs |> filter(x => x > ?H1)', 'whole body'), ('xs |> map(x => x / 2)', 'no division'), ('sum(xs)', 'xs |> sum'), ('xs |> sum()', 'no brackets'), ('xs |> map(x => abs(x))', 'cannot be called'),
    ('xs |> filter(x => x)', 'needs a comparison'), ('xs |> filter(x => x > 1 && x > 2)', 'two filter stages'), ('xs |> map((x) => x)', 'without brackets'), ('xs |> filter(x > 2)', 'without brackets'),
    ('xs |> map(xs => xs)', 'another variable'), ('xs |> map(x => y)', 'x, xs'), ('xs |> map(x => xs * 2)', 'whole list'), ('xs |> sum |> map(x => x)', 'Nothing can follow sum'),
    ('xs |> sum', '-> i32 is the right'), ('xs |> count', 'map(x => 1) |> sum'), ('xs > 3', 'only as filter'), ('{ xs }', 'one expression'), ('xs[0]', 'indexing'),
]
WHOLE = [
    ('fn f(t: Duration<ms>) -> Duration = t', 'names its unit'), ('fn f(t: Duration<ms>) -> Duration<s> = t', 'no conversion'), ('fn f(t: Duration<ms>) -> Duration<ms> = t + 1', 'no arithmetic on durations'),
    ('fn f(a: i32, b: i32) -> i32 = a', 'one parameter'), ('fn f(a: int) -> i32 = a', 'The types are'), ('fn f(a: i32) = a', 'result type'), ('def f(a): return a', 'only functions'),
    ('fn f(xs: [i32]) -> i32 = xs |> map(x => x)', '|> sum, or'),
]
for text, part in [('fn f(xs: [i32]) -> [i32] = ' + a, b) for a, b in CASES] + WHOLE:
    d = compile_source(text)['diagnostics'][0]
    before = repr(d)
    said = advise(d, text)
    assert said and part in said, (text, d, said)
    assert repr(d) == before and advise(d, text) == said

# the forms that the help recommends mean the same as the comparison, checked by running them
from nick.runner import run
XS = list(range(-9, 10))
for body, keep in [('5 > x', lambda x: x < 5), ('5 + 1 > x', lambda x: x <= 5), ('x > 5 - 1', lambda x: x >= 5)]:
    r = compile_source(f'fn f(xs: [i32]) -> [i32] = xs |> filter(x => {body})')
    assert run(r['artifact'], 'f', XS)['value'] == [x for x in XS if keep(x)]
r = compile_source('fn f(xs: [i32]) -> [i32] = xs |> filter(x => x > 5 - 1) |> filter(x => 5 + 1 > x)')
assert run(r['artifact'], 'f', XS)['value'] == [5]
# odd input never breaks it
for text in ['', '>', '=', '?', '\u00e4 <', 'fn f(xs: [i32]) -> i32 = xs |> filter(x => x >', '\ud800', 'fn f(xs: [i32]) -> i32 = xs |> filter(x => x =', 'fn f(xs: [i32]) -> i32 = xs |> map(x => x >=']:
    for d in compile_source(text)['diagnostics']:
        assert advise(d, text) is None or type(advise(d, text)) is str
