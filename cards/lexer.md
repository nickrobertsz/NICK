---
agent: ps4-1
target: nick/lexer.py
test: tests/cards/test_lexer.py
needs: 
---
`from nick.model import diag, SourceError, RESERVED, I32_MAX`
`tokenize(source)` returns the list of tokens, ending with one `'eof'` token with text `''` and span [n, n], n = length of the source in bytes.
- Whitespace is only space, tab, `\r` and `\n`.
- Symbols, longest match first: `|>`, `->`, `=>`, then `( ) [ ] < > : = + - * ?`. The kind is the text itself.
- Identifier: ASCII letter or underscore, then ASCII letters, digits, underscores. kind is the word itself when it is in RESERVED, otherwise `'id'`.
- Integer: ASCII digits only, kind `'int'`. When the value is above I32_MAX raise `SourceError(diag('LITERAL_RANGE', 'module', span, '0..2147483647', text))`. Compare safely for very long literals: strip leading zeros first; more than 10 digits is out of range without calling int().
- Any other character: raise `SourceError(diag('UNSUPPORTED_SYNTAX', 'module', span, 'a token of the language', character))`, span covers all bytes of that character.
- Spans are BYTES, positions in a Python str are characters. Every character before an accepted token is ASCII, because any other character raises, so the byte offset of a token equals its character index; the span of a refused character is [i, i + len(ch.encode('utf-8', 'surrogatepass'))].
- Never use str.isdigit, isalpha or isspace (they accept non-ASCII characters); compare with explicit strings of characters.
