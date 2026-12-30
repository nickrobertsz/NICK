from nick.model import diag

def check_names(module):
    diagnostics = []
    seen_functions = set()
    seen_holes = set()
    for fn in module['functions']:
        where = fn['name']
        scope = {fn['param']: 'param'}
        if fn['name'] in seen_functions:
            diagnostics.append(diag('DUPLICATE_FUNCTION', fn['name'], fn['name_span'], 'a unique function name', fn['name']))
        else:
            seen_functions.add(fn['name'])
        check_stage(fn['body'], scope, where, fn['name'], diagnostics, seen_holes)
    return diagnostics

def check_stage(node, scope, where, target, diagnostics, seen_holes):
    if node['op'] == 'int':
        return
    if node['op'] == 'hole':
        if node['label'] in seen_holes:
            diagnostics.append(diag('DUPLICATE_HOLE', where, node['span'], 'a unique hole label', node['label']))
        seen_holes.add(node['label'])
        return
    if node['op'] == 'name':
        if node['name'] in scope:
            node['binding'] = scope[node['name']]
        else:
            node['binding'] = None
            diagnostics.append(diag('UNBOUND_NAME', where, node['span'], sorted(scope), node['name']))
        return
    if node['op'] in ('add', 'sub', 'mul'):
        check_stage(node['left'], scope, where, target, diagnostics, seen_holes)
        check_stage(node['right'], scope, where, target, diagnostics, seen_holes)
        return
    if node['op'] == 'neg':
        check_stage(node['operand'], scope, where, target, diagnostics, seen_holes)
        return
    if node['op'] in ('sum', 'count', 'unknown'):
        check_stage(node['source'], scope, where, target, diagnostics, seen_holes)
        return
    if node['op'] == 'filter':
        check_stage(node['source'], scope, where, target, diagnostics, seen_holes)
        if node['var'] in scope:
            diagnostics.append(diag('SHADOWED_NAME', node['path'], node['var_span'], 'a new name', node['var']))
        new_scope = {**scope, node['var']: node['path']}
        check_stage(node['left'], new_scope, node['path'], target, diagnostics, seen_holes)
        check_stage(node['right'], new_scope, node['path'], target, diagnostics, seen_holes)
        return
    if node['op'] == 'map':
        check_stage(node['source'], scope, where, target, diagnostics, seen_holes)
        if node['var'] in scope:
            diagnostics.append(diag('SHADOWED_NAME', node['path'], node['var_span'], 'a new name', node['var']))
        new_scope = {**scope, node['var']: node['path']}
        check_stage(node['body'], new_scope, node['path'], target, diagnostics, seen_holes)
        return
