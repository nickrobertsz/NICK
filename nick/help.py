"""One sentence for a finding: how this profile writes what stands there. Help never changes what is accepted and never claims to know the intent."""
import re

NO_CHOICE = 'A comparison exists only as filter(x => a > b). There is no if, no ?: and no true or false value: choose elements with a filter stage, then map or sum them.'
MINUS = 'There is no minus sign in front of a value: write 0 - x, and (0 - 3) for a negative number.'
WORDS = {
    '!': 'There is no "not". a != b cannot be one filter; for a sum or a count, subtract the elements where a equals b.',
    '&': 'There is no "and": use two filter stages, filter(x => ...) |> filter(x => ...).',
    '/': 'There is no division and there are no comments.',
    '%': 'There is no remainder operator and no division.',
    '#': 'There are no comments.',
    ',': 'A function has exactly one parameter, and filter and map take exactly one lambda.',
    '.': 'There are no decimal numbers, fields or methods. Stages are joined with |>, as in xs |> sum.',
    ';': 'Nothing ends an expression: leave the semicolon out.',
    '{': 'A body is one expression after =, without braces, statements or return.',
    '}': 'A body is one expression after =, without braces, statements or return.',
    '[': 'There is no list literal and no indexing. [i32] is only a type.',
}


def _compare(before, at):
    """before: text up to the comparison, at: text from its first character."""
    m = re.match(r'(<=|>=|==|<|=)\s*(\d+)?', at)
    left = re.search(r'=>\s*(\d{1,10})\s*$', before)
    if left and m[1] in ('<', '<='):
        k = int(left[1])
        return f'The only comparison is >. {k} {m[1]} a is written a > ' + (str(k) if m[1] == '<' else str(k - 1) if k else '0 - 1') + '.'
    n = int(m[2]) if m[2] and len(m[2]) < 11 else None
    if m[1] == '<':
        return 'The only comparison is >. Swap the sides: a < b is written b > a' + (f', here {n} > ...' if n is not None else '') + '.'
    if m[1] == '<=':
        return 'The only comparison is >. For whole numbers a <= b is written b + 1 > a' + (f', here {n + 1} > ...' if n is not None else '') + '.'
    if m[1] == '>=':
        return 'The only comparison is >. For whole numbers a >= b is written a > b - 1' + (f', here ... > {n - 1}' if n else '') + '.'
    return 'There is no ==. a equals b when two filters both keep it: filter(x => a > b - 1) |> filter(x => b + 1 > a).'


def _syntax(d, before, at):
    word, want = d['actual'], d['expected']
    inside = re.search(r'\b(filter|map)\s*\(\s*\w+\s*=>[^|]*$', before)
    if word in ('<', '=', '>') and want != '->':
        if word == '=' and before.endswith('>') and not before.endswith('->'):
            before, at = before[:-1], '>' + at
        if inside and inside[1] == 'filter' and at[:1] != '>' or at[:2] == '>=' and inside and inside[1] == 'filter':
            return _compare(before, at)
        if inside or want == 'fn':
            return NO_CHOICE
    if word == '-' and want == 'an expression':
        return MINUS
    if word == '?':
        return 'A hole is only allowed as the whole body of a function: = ?H001. It cannot stand inside an expression.' if want == 'an expression' else NO_CHOICE
    if want == '<' and re.search(r'\bDuration\s*$', before):
        return 'A duration type always names its unit: Duration<s>, Duration<ms> or Duration<us>.'
    if want == '>' and word == ')':
        return 'filter needs a comparison: filter(x => a > b).'
    if want == '->':
        return 'The result type is required: fn name(x: i32) -> i32 = ...'
    if want == 'a type':
        return 'The types are i32, [i32], Duration<s>, Duration<ms> and Duration<us>.'
    if want in ('=>', 'id') and inside is None and re.search(r'\b(filter|map)\s*\([^)]*$', before):
        return 'A stage takes a lambda without brackets around its variable: map(x => x + 1).'
    if word in ('filter', 'map', 'sum') and want == 'an expression':
        return f'{word} is a stage, not a function: write xs |> {word}.'
    if word == '(' and re.search(r'\bsum\s*$', before):
        return 'sum has no brackets: xs |> sum.'
    if word == '(' and re.search(r'\w\s*$', before):
        return 'Functions cannot be called. Write the expression itself.'
    if word == '|>':
        return 'A pipeline inside a comparison, a sum or a lambda needs its own brackets: (xs |> sum).'
    if word in ('+', '-', '*') and re.search(r'\|>\s*(sum|(filter|map)\s*\(.*\))\s*$', before, re.S):
        return 'A pipeline that is part of arithmetic needs its own brackets: (xs |> sum) - 1.'
    if word == ',' and re.search(r'=\s*\[[^\]]*$', before):
        return WORDS['[']
    if word in WORDS:
        return WORDS[word]
    if want == 'fn':
        return 'A program is only functions, fn name(x: type) -> type = body, and a body is one expression. The text up to here was already complete, or is no function.'
    return None


def advise(d, source):
    raw = source.encode('utf-8', 'surrogatepass')
    before, at = (x.decode('utf-8', 'replace') for x in (raw[:d['span'][0]], raw[d['span'][0]:]))
    code, want, got = d['code'], d['expected'], d['actual']
    if code == 'UNSUPPORTED_SYNTAX':
        return _syntax(d, before, at)
    if code == 'UNKNOWN_STAGE':
        return 'The only stages are filter, map and sum. To count elements: map(x => 1) |> sum.'
    if code == 'UNBOUND_NAME':
        return f"Names that can be used here: {', '.join(want)}."
    if code == 'SHADOWED_NAME':
        return f'{got} is already in use here. Give the lambda another variable and use that one in its body.'
    if code == 'UNIT_MISMATCH':
        return 'There is no conversion between units. Declare the unit of the value, or leave a hole until the conversion is decided.'
    if code == 'TYPE_MISMATCH' and '/' not in d['target'] and re.search(r'\)\s*->[^=]*=\s*\(*\s*$', before):
        if (want, got) == ('[i32]', 'i32'):
            return 'The body gives one number, but the signature after -> says a list. Either -> i32 is the right result type, or the body must not end in a number.'
        if (want, got) == ('i32', '[i32]'):
            return 'The body gives a list, but the signature after -> says one number. Either end the body with |> sum, or -> [i32] is the right result type.'
    if code == 'TYPE_MISMATCH':
        if (want, got) == ('i32', '[i32]'):
            return 'This is a whole list where one number is needed. Use the lambda variable for one element, or (xs |> sum) for the total.'
        if (want, got) == ('[i32]', 'i32'):
            return 'A stage needs a list on its left, but this is one number. Nothing can follow sum.'
        if got.startswith('Duration'):
            return 'There is no arithmetic on durations in this version; they can only be passed on.'
    return None
