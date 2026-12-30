from nick.model import diag, SourceError, RESERVED, I32_MAX

SYMBOLS = ('|>', '->', '=>', '>=', '<=', '==', '!=', '(', ')', '[', ']', '<', '>', ':', '=', '+', '-', '*', '?')
ASCII_LETTERS = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
ASCII_DIGITS = '0123456789'
ASCII_ID_START = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_'
ASCII_ID_CHARS = ASCII_ID_START + ASCII_DIGITS
WHITESPACE = ' \t\r\n'


def tokenize(source: str) -> list:
    tokens = []
    i = 0
    n = len(source)
    while i < n:
        ch = source[i]
        if ch in WHITESPACE:
            i += 1
            continue
        if ch in ASCII_DIGITS:
            start = i
            j = i
            while j < n and source[j] in ASCII_DIGITS:
                j += 1
            text = source[i:j]
            i = j
            digits = text.lstrip('0')
            if len(digits) > 10:
                raise SourceError(diag('LITERAL_RANGE', 'module', [start, i], '0..2147483647', text))
            if int(digits or '0') > I32_MAX + 1:
                raise SourceError(diag('LITERAL_RANGE', 'module', [start, i], '0..2147483647', text))
            tokens.append({'kind': 'int', 'text': text, 'span': [start, i]})
            continue
        if ch in ASCII_ID_START:
            start = i
            j = i + 1
            while j < n and source[j] in ASCII_ID_CHARS:
                j += 1
            text = source[i:j]
            i = j
            if text in RESERVED:
                tokens.append({'kind': text, 'text': text, 'span': [start, i]})
            else:
                tokens.append({'kind': 'id', 'text': text, 'span': [start, i]})
            continue
        for symbol in SYMBOLS:
            if source.startswith(symbol, i):
                tokens.append({'kind': symbol, 'text': symbol, 'span': [i, i + len(symbol)]})
                i += len(symbol)
                break
        else:
            raise SourceError(diag('UNSUPPORTED_SYNTAX', 'module', [i, i + len(source[i].encode('utf-8', 'surrogatepass'))], 'a token of the language', source[i]))
    tokens.append({'kind': 'eof', 'text': '', 'span': [n, n]})
    return tokens
