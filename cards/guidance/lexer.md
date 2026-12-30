The mistake: `ch in '=>'` is true for a single `=` or `>`. Compare the SOURCE TEXT with each symbol instead. Replace all the symbol branches by one loop over SYMBOLS (it lists the long ones first already):
```
        for symbol in SYMBOLS:
            if source.startswith(symbol, i):
                tokens.append({'kind': symbol, 'text': symbol, 'span': [i, i + len(symbol)]})
                i += len(symbol)
                break
        else:
            raise SourceError(...)   # as you have it now
```
For the literal: use `digits = text.lstrip('0')`, and `int(digits or '0')` for the comparison, so int() never sees a very long text. Remove the second, repeated branch for letters.
