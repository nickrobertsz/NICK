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
        if fn['body']['op'] == 'hole':
            if fn['body']['label'] in seen_holes:
                diagnostics.append(diag('DUPLICATE_HOLE', fn['name'], fn['body']['span'], 'a unique hole label', fn['body']['label']))
            else:
                seen_holes.add(fn['body']['label'])
        check_stage(fn['body'], scope, where, fn['name'], diagnostics)
    return diagnostics

def check_stage(node, scope, where, target, diagnostics):
    if node['op'] == 'int':
        return
    if node['op'] == 'hole':
        return
    if node['op'] == 'name':
        if node['name'] in scope:
            node['binding'] = scope[node['name']]
        else:
            node['binding'] = None
            diagnostics.append(diag('UNBOUND_NAME', where, node['span'], sorted(scope), node['name']))
        return
    if node['op'] in ('add', 'sub', 'mul'):
        check_stage(node['left'], scope, where, target, diagnostics)
        check_stage(node['right'], scope, where, target, diagnostics)
        return
    if node['op'] == 'filter':
        check_stage(node['source'], scope, where, target, diagnostics)
        if node['var'] in scope:
            diagnostics.append(diag('SHADOWED_NAME', node['path'], node['var_span'], 'a new name', node['var']))
        new_scope = {**scope, node['var']: node['path']}
        check_stage(node['left'], new_scope, node['path'], target, diagnostics)
        check_stage(node['right'], new_scope, node['path'], target, diagnostics)
        return
    if node['op'] == 'map':
        check_stage(node['source'], scope, where, target, diagnostics)
        if node['var'] in scope:
            diagnostics.append(diag('SHADOWED_NAME', node['path'], node['var_span'], 'a new name', node['var']))
        new_scope = {**scope, node['var']: node['path']}
        check_stage(node['body'], new_scope, node['path'], target, diagnostics)
        return
    if node['op'] == 'sum':
        check_stage(node['source'], scope, where, target, diagnostics)
        return
    if node['op'] == 'unknown':
        check_stage(node['source'], scope, where, target, diagnostics)
        return
