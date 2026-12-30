from nick.compiler import compile_source
from nick.help import advise

CASES = [
    ('xs |> filter(x => x = 5)', 'written =='), ('xs |> filter(x => x => 5)', 'comparisons are'), ('xs |> filter(x => 1 < x < 5)', 'one comparison'), ('xs |> filter(x => x > 1 == 2)', 'one comparison'), ('[3, 4]', 'no list literal'),
    ('xs |> filter(x => x > xs |> sum)', 'own brackets'), ('xs |> sum - 1', 'own brackets'), ('xs |> count - 1', 'own brackets'), ('(xs |> map(x => x)) |> sum + (xs |> sum)', 'own brackets'),
    ('xs |> map(x => x > 3)', 'only inside filter'), ('xs |> map(x => (x > 3))', 'only inside filter'), ('xs |> map(x => x == 3 ? 1 : 0)', 'only inside filter'), ('xs |> map(x => x >= 3)', 'only inside filter'),
    ('xs |> map(x => x / 2)', 'no division'), ('sum(xs)', 'xs |> sum'), ('count(xs)', 'xs |> count'), ('xs |> sum()', 'no brackets'), ('xs |> count()', 'count has no brackets'), ('xs |> map(x => abs(x))', 'cannot be called'),
    ('xs |> filter(x => x)', 'needs a comparison'), ('xs |> filter(x => x > 1 && x > 2)', 'two filter stages'), ('xs |> map((x) => x)', 'without brackets'), ('xs |> filter(x > 2)', 'without brackets'),
    ('xs |> map(xs => xs)', 'another variable'), ('xs |> map(x => y)', 'x, xs'), ('xs |> map(x => xs * 2)', 'whole list'), ('xs |> sum |> map(x => x)', 'Nothing can follow sum'),
    ('xs |> sum', '-> i32 is the right'), ('xs |> ?H1', 'not a stage'), ('xs |> size', 'sum and count'), ('xs |> count', '-> i32 is the right'), ('xs > 3', 'only inside filter'), ('{ xs }', 'one expression'), ('xs[0]', 'indexing'),
]
WHOLE = [
    ('fn f(t: Duration<ms>) -> Duration = t', 'names its unit'), ('fn f(t: Duration<ms>) -> Duration<s> = t', 'no conversion'), ('fn f(t: Duration<ms>) -> Duration<ms> = t + 1', 'no arithmetic on durations'),
    ('fn f(a: i32, b: i32) -> i32 = a', 'one parameter'), ('fn f(a: int) -> i32 = a', 'The types are'), ('fn f(a: i32) = a', 'result type'), ('def f(a): return a', 'only functions'),
    ('fn f(xs: [i32]) -> i32 = xs |> map(x => x)', '|> sum or |> count, or'),
]
for text, part in [('fn f(xs: [i32]) -> [i32] = ' + a, b) for a, b in CASES] + WHOLE:
    d = compile_source(text)['diagnostics'][0]
    before = repr(d)
    said = advise(d, text)
    assert said and part in said, (text, d, said)
    assert repr(d) == before and advise(d, text) == said

# odd input never breaks it
for text in ['', '>', '=', '?', '\u00e4 <', 'fn f(xs: [i32]) -> i32 = xs |> filter(x => x >', '\ud800', 'fn f(xs: [i32]) -> i32 = xs |> filter(x => x =', 'fn f(xs: [i32]) -> i32 = xs |> map(x => x >=']:
    for d in compile_source(text)['diagnostics']:
        assert advise(d, text) is None or type(advise(d, text)) is str
