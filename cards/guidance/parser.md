Your last version is right except for four places. Copy these four blocks and keep everything else exactly as it is.
1. atom, the bracket branch: the '(' was taken already by `t = self.take()`, so NO second take. And an error must point at the token itself:
```
    def atom(self):
        t = self.tok()
        if t['kind'] not in ('id', 'int', '('):
            self.fail('an expression')
        self.take()
        if t['kind'] == 'id':
            return {'op': 'name', 'name': t['text'], 'span': t['span']}
        if t['kind'] == 'int':
            return {'op': 'int', 'value': int(t['text']), 'span': t['span']}
        node = self.expr()
        self.need(')')
        return node
```
2. The beginning of stage, up to `if kind == 'filter':`
```
        t = self.tok()
        if t['kind'] not in ('id', 'filter', 'map', 'sum'):
            self.fail('a stage')
        self.take()
        kind = t['kind']
        self.current_scope['count'] += 1
        path = f"{self.current_scope['path']}/stage/{self.current_scope['count']}"
        if kind == 'id':
            self.diagnostics.append(diag('UNKNOWN_STAGE', path, t['span'], ['filter', 'map', 'sum'], t['text']))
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
```
3. The end of the method parse_module: `functions = None` and `return (functions, ...)` are wrong. In the except branch: `return None, self.diagnostics + [e.diagnostic]`. After the try: `return {'functions': functions}, self.diagnostics`. The module function parse_module then is only:
```
def parse_module(source):
    try:
        p = Parser(source)
    except SourceError as e:
        return None, [e.diagnostic]
    return p.parse_module(source)
```
4. parse_expression: `p.push_scope('expr')` instead of setting current_scope.
