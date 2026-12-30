from nick.model import diag

def check_types(module):
    diagnostics = []
    def visit(node, where, fn=None):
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
            left = visit(node['left'], where, fn)
            right = visit(node['right'], where, fn)
            for op, val in ((node['left'], left), (node['right'], right)):
                if val not in ('i32', 'unknown'):
                    diagnostics.append(diag('TYPE_MISMATCH', where, op['span'], 'i32', val))
            node['type'] = 'i32'
            return 'i32'
        if node['op'] in ('filter', 'map', 'sum'):
            path = node['path']
            source_type = visit(node['source'], where, fn)
            if source_type not in ('[i32]', 'unknown'):
                diagnostics.append(diag('TYPE_MISMATCH', path, node['source']['span'], '[i32]', source_type))
            if node['op'] == 'filter':
                left = visit(node['left'], path, fn)
                right = visit(node['right'], path, fn)
                for op, val in ((node['left'], left), (node['right'], right)):
                    if val not in ('i32', 'unknown'):
                        diagnostics.append(diag('TYPE_MISMATCH', path, op['span'], 'i32', val))
                node['type'] = '[i32]'
                return '[i32]'
            elif node['op'] == 'map':
                body = visit(node['body'], path, fn)
                if body not in ('i32', 'unknown'):
                    diagnostics.append(diag('TYPE_MISMATCH', path, node['body']['span'], 'i32', body))
                node['type'] = '[i32]'
                return '[i32]'
            else:
                node['type'] = 'i32'
                return 'i32'
        if node['op'] == 'unknown':
            visit(node['source'], where, fn)
            node['type'] = 'unknown'
            return 'unknown'
        if node['op'] == 'hole':
            node['type'] = fn['return_type']
            return fn['return_type']
        return 'unknown'
    for fn in module['functions']:
        visit(fn['body'], fn['name'], fn)
        actual, expected = fn['body']['type'], fn['return_type']
        if actual != expected and actual != 'unknown':
            units = actual.startswith('Duration<') and expected.startswith('Duration<')
            code = 'UNIT_MISMATCH' if units else 'TYPE_MISMATCH'
            diagnostics.append(diag(code, fn['name'], fn['body']['span'], expected, actual))
    return diagnostics
