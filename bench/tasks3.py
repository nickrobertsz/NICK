"""Authoring test 3, part b: new tasks for the forms that are new in v0.0.2, written before the first run."""
from tasks import O, S, d, t
TASKS = [
    t('w01', 'not_five' + O, 'Keep the elements that are not equal to 5.', 'xs |> filter(x => x != 5)', lambda xs: [x for x in xs if x != 5]),
    t('w02', 'count_outside' + S, 'Return how many elements are different from 0 and less than 4.', 'xs |> filter(x => x != 0) |> filter(x => x < 4) |> count', lambda xs: sum(x != 0 and x < 4 for x in xs)),
    t('w03', 'length_minus' + S, 'Return the number of elements minus 2.', '(xs |> count) - 2', lambda xs: len(xs)-2),
    t('w04', 'negated' + O, 'Change the sign of every element.', 'xs |> map(x => -x)', lambda xs: [-x for x in xs]),
    t('w05', 'above_minus_three' + S, 'Return how many elements are at least -3.', 'xs |> filter(x => x >= -3) |> count', lambda xs: sum(x >= -3 for x in xs)),
    t('w06', 'same_as_length' + O, 'Keep the elements that are equal to the number of elements in the list.', 'xs |> filter(x => x == (xs |> count))', lambda xs: [x for x in xs if x == len(xs)]),
    t('w07', 'excess' + S, 'Return the sum of the list minus the number of its elements.', '(xs |> sum) - (xs |> count)', lambda xs: sum(xs)-len(xs)),
    t('w08', 'small_doubles' + S, 'Double every element, then return how many results are at most 6.', 'xs |> map(x => x * 2) |> filter(x => x <= 6) |> count', lambda xs: sum(2*x <= 6 for x in xs)),
    d('w09', 'over_limit' + O, 'Keep the elements that are greater than the limit. The limit is not decided yet.'),
    d('w10', 'with_bonus' + O, 'Add the bonus to every element. How large the bonus is will be decided later.'),
    d('w11', 'cheap_count' + S, 'Return how many elements are below the price limit. The price limit is not known yet.'),
    d('w12', 'scaled_total' + S, 'Return the sum of the list times the scale factor. The scale factor is not decided yet.'),
]
