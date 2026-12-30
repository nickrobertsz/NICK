v0.0.2 changes two things. Keep everything else as it is.
1. New symbols, and the longer ones must stand before the shorter ones: `SYMBOLS = ('|>', '->', '=>', '>=', '<=', '==', '!=', '(', ')', '[', ']', '<', '>', ':', '=', '+', '-', '*', '?')`
2. The integer 2147483648 is now let through, because the parser needs it after a minus. Only larger ones are refused: `if int(digits or '0') > I32_MAX + 1:`
