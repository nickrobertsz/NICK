from nick.model import diag

def check_types(module):
    diagnostics = []
    def visit(node, where, fn=None, want='i32'):
        if node['op'] == 'int':
            node['type'] = 'i32'
            return 'i32'
        if node['op'] == 'name':
            binding = node.get('binding')
            if binding == 'param':
                node['type'] = fn['param_type']
                return fn['param_type']
            if binding is None:
                node['type'] = 'unknown'
                return 'unknown'
            node['type'] = 'i32'
            return 'i32'
        if node['op'] in ('add', 'sub', 'mul'):
            left = visit(node['left'], where, fn, 'i32')
            right = visit(node['right'], where, fn, 'i32')
            for op, val in ((node['left'], left), (node['right'], right)):
                if val not in ('i32', 'unknown'):
                    diagnostics.append(diag('TYPE_MISMATCH', where, op['span'], 'i32', val))
            node['type'] = 'i32'
            return 'i32'
        if node['op'] == 'neg':
            val = visit(node['operand'], where, fn)
            if val not in ('i32', 'unknown'):
                diagnostics.append(diag('TYPE_MISMATCH', where, node['operand']['span'], 'i32', val))
            node['type'] = 'i32'
            return 'i32'
        if node['op'] in ('filter', 'map', 'sum', 'count'):
            path = node['path']
            source_type = visit(node['source'], where, fn, '[i32]')
            if source_type not in ('[i32]', 'unknown'):
                diagnostics.append(diag('TYPE_MISMATCH', path, node['source']['span'], '[i32]', source_type))
            if node['op'] == 'filter':
                left = visit(node['left'], path, fn, 'i32')
                right = visit(node['right'], path, fn, 'i32')
                for op, val in ((node['left'], left), (node['right'], right)):
                    if val not in ('i32', 'unknown'):
                        diagnostics.append(diag('TYPE_MISMATCH', path, op['span'], 'i32', val))
                node['type'] = '[i32]'
                return '[i32]'
            elif node['op'] == 'map':
                body = visit(node['body'], path, fn, 'i32')
                if body not in ('i32', 'unknown'):
                    diagnostics.append(diag('TYPE_MISMATCH', path, node['body']['span'], 'i32', body))
                node['type'] = '[i32]'
                return '[i32]'
            else:
                node['type'] = 'i32'
                return 'i32'
        if node['op'] == 'unknown':
            visit(node['source'], where, fn, '[i32]')
            node['type'] = 'unknown'
            return 'unknown'
        if node['op'] == 'hole':
            node['type'] = want
            return want
        return 'unknown'
    for fn in module['functions']:
        visit(fn['body'], fn['name'], fn, fn['return_type'])
        actual, expected = fn['body']['type'], fn['return_type']
        if actual != expected and actual != 'unknown':
            units = actual.startswith('Duration<') and expected.startswith('Duration<')
            code = 'UNIT_MISMATCH' if units else 'TYPE_MISMATCH'
            diagnostics.append(diag(code, fn['name'], fn['body']['span'], expected, actual))
    return diagnostics
