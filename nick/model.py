"""Shared definitions. Every other module uses these; see docs/INTERFACES.md."""
I32_MIN, I32_MAX = -2147483648, 2147483647
RESERVED = ('fn', 'i32', 'Duration', 'filter', 'map', 'sum')
STAGES = ('filter', 'map', 'sum', 'count')      # count is an ordinary name outside of a stage, so it is not reserved
COMPARE = {'>': 'gt', '<': 'lt', '>=': 'ge', '<=': 'le', '==': 'eq', '!=': 'ne'}
UNITS = ('s', 'ms', 'us')


def diag(code, target, span, expected, actual):
    """One finding of the compiler. Session identity (id, base, draft, repairs) is added by the session."""
    return {'code': code, 'target': target, 'span': [span[0], span[1]], 'origin': 'derived', 'severity': 'error',
            'expected': expected, 'actual': actual}


class SourceError(Exception):
    """Raised by the lexer and inside the parser for text outside the grammar. Holds one diagnostic."""

    def __init__(self, diagnostic):
        super().__init__(diagnostic['code'])
        self.diagnostic = diagnostic
