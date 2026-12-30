from nick.lexer import tokenize
from nick.model import diag, SourceError, STAGES, UNITS


class Parser:
    def __init__(self, source):
        self.tokens = tokenize(source)
        self.i = 0
        self.diagnostics = []
        self.scopes = []
        self.current_scope = None

    def tok(self):
        return self.tokens[self.i]

    def take(self):
        t = self.tokens[self.i]
        self.i += 1
        return t

    def end(self):
        return self.tokens[self.i - 1]['span'][1]

    def fail(self, expected):
        t = self.tok()
        raise SourceError(diag('UNSUPPORTED_SYNTAX', self.current_scope['path'] if self.current_scope else 'module', t['span'], expected, t['text'] if t['kind'] != 'eof' else 'end of input'))

    def need(self, kind):
        if self.tok()['kind'] != kind:
            self.fail(kind)
        return self.take()

    def push_scope(self, path):
        self.current_scope = {'path': path, 'count': 0}
        self.scopes.append(self.current_scope)

    def pop_scope(self):
        self.scopes.pop()
        if self.scopes:
            self.current_scope = self.scopes[-1]
        else:
            self.current_scope = None

    def stage(self, source, start):
        t = self.tok()
        if t['kind'] not in ('id', 'filter', 'map', 'sum'):
            self.fail('a stage')
        if t['kind'] == 'id':
            self.diagnostics.append(diag('UNKNOWN_STAGE', self.current_scope['path'], t['span'], ['filter', 'map', 'sum'], t['text']))
            path = self.current_scope['path']
            if self.tok()['kind'] == '(':
                depth = 0
                while True:
                    if self.tok()['kind'] == 'eof':
                        self.fail(')')
                    k = self.take()['kind']
                    if k == '(':
                        depth += 1
                    elif k == ')':
                        depth -= 1
                    if depth == 0:
                        break
            return {'op': 'unknown', 'source': source, 'name': t['text'], 'name_span': t['span'], 'path': path, 'span': [start, self.end()]}
        kind = t['kind']
        self.take()
        self.current_scope['count'] += 1
        path = f"{self.current_scope['path']}/stage/{self.current_scope['count']}"
        if kind == 'filter':
            self.need('(')
            var = self.need('id')
            self.need('=>')
            self.push_scope(path)
            left = self.total()
            self.need('>')
            right = self.total()
            self.pop_scope()
            self.need(')')
            return {'op': 'filter', 'source': source, 'left': left, 'right': right, 'var': var['text'], 'var_span': var['span'], 'path': path, 'span': [start, self.end()]}
        if kind == 'map':
            self.need('(')
            var = self.need('id')
            self.need('=>')
            self.push_scope(path)
            body = self.total()
            self.pop_scope()
            self.need(')')
            return {'op': 'map', 'source': source, 'body': body, 'var': var['text'], 'var_span': var['span'], 'path': path, 'span': [start, self.end()]}
        if kind == 'sum':
            return {'op': 'sum', 'source': source, 'path': path, 'span': [start, self.end()]}
        self.fail('a stage')

    def total(self):
        start = self.tok()['span'][0]
        left = self.product()
        while self.tok()['kind'] in ('+', '-'):
            op = 'add' if self.tok()['kind'] == '+' else 'sub'
            self.take()
            right = self.product()
            left = {'op': op, 'left': left, 'right': right, 'span': [start, self.end()]}
        return left

    def product(self):
        start = self.tok()['span'][0]
        left = self.atom()
        while self.tok()['kind'] == '*':
            self.take()
            right = self.atom()
            left = {'op': 'mul', 'left': left, 'right': right, 'span': [start, self.end()]}
        return left

    def atom(self):
        t = self.take()
        if t['kind'] == 'id':
            return {'op': 'name', 'name': t['text'], 'span': t['span']}
        if t['kind'] == 'int':
            return {'op': 'int', 'value': int(t['text']), 'span': t['span']}
        if t['kind'] == '(':
            self.take()
            node = self.expr()
            self.need(')')
            return node
        self.fail('an expression')

    def expr(self):
        start = self.tok()['span'][0]
        node = self.total()
        while self.tok()['kind'] == '|>':
            self.take()
            node = self.stage(node, start)
        return node

    def type_(self):
        if self.tok()['kind'] == 'i32':
            self.take()
            return 'i32'
        if self.tok()['kind'] == '[':
            self.take()
            self.need('i32')
            self.need(']')
            return '[i32]'
        if self.tok()['kind'] == 'Duration':
            self.take()
            self.need('<')
            if self.tok()['kind'] != 'id' or self.tok()['text'] not in UNITS:
                self.fail('s, ms or us')
            unit = self.take()['text']
            self.need('>')
            return f'Duration<{unit}>'
        self.fail('a type')

    def function(self):
        start = self.tok()['span'][0]
        self.need('fn')
        name = self.need('id')
        self.push_scope(name['text'])
        self.need('(')
        param = self.need('id')
        self.need(':')
        param_type = self.type_()
        self.need(')')
        self.need('->')
        return_start = self.tok()['span'][0]
        return_type = self.type_()
        return_end = self.end()
        self.need('=')
        if self.tok()['kind'] == '?':
            hole_start = self.tok()['span'][0]
            self.take()
            label = self.need('id')
            node = {'op': 'hole', 'label': label['text'], 'span': [hole_start, self.end()]}
        else:
            node = self.expr()
        self.pop_scope()
        return {'name': name['text'], 'name_span': name['span'], 'param': param['text'], 'param_span': param['span'], 'param_type': param_type, 'return_type': return_type, 'return_span': [return_start, return_end], 'body': node, 'span': [start, self.end()]}

    def parse_module(self, source):
        self.tokens = tokenize(source)
        self.i = 0
        self.diagnostics = []
        self.scopes = []
        self.current_scope = None
        functions = []
        try:
            while True:
                func = self.function()
                functions.append(func)
                if self.tok()['kind'] == 'eof':
                    break
        except SourceError as e:
            self.diagnostics.append(e.diagnostic)
            functions = None
        return (functions, self.diagnostics)


def parse_expression(source):
    p = Parser(source)
    p.current_scope = {'path': 'expr', 'count': 0}
    node = p.expr()
    if p.tok()['kind'] != 'eof':
        p.fail('end of input')
    if p.diagnostics:
        raise SourceError(p.diagnostics[0])
    return node


def parse_module(source):
    try:
        p = Parser(source)
        functions, diagnostics = p.parse_module(source)
        return ({'functions': functions}, diagnostics)
    except SourceError as e:
        return None, [e.diagnostic]
