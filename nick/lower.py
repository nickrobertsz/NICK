"""Lower a graph into an instruction stream."""

from nick import VERSION


def lower(graph):
    """Turn a graph into the instruction stream."""
    artifact = {'version': VERSION, 'functions': {}}
    for gf in graph['functions']:
        artifact['functions'][gf['name']] = {
            'param_type': gf['param_type'],
            'return_type': gf['return_type'],
            'slots': 0,
            'code': [],
        }
        nodes = {}
        for gn in gf['nodes']:
            nodes[gn['id']] = gn
        slot_of = {'param': 0}
        code = []
        emit(gf['root'], nodes, slot_of, code)
        artifact['functions'][gf['name']]['slots'] = len(slot_of)
        artifact['functions'][gf['name']]['code'] = code
        artifact['functions'][gf['name']]['code'].append(['return'])
    return artifact


def lower_function(gf):
    """Lower one function into its instruction stream."""
    nodes = {}
    for gn in gf['nodes']:
        nodes[gn['id']] = gn
    slot_of = {'param': 0}
    code = []
    emit(gf['root'], nodes, slot_of, code)
    return {
        'param_type': gf['param_type'],
        'return_type': gf['return_type'],
        'slots': len(slot_of),
        'code': code,
    }


def emit(node_id, nodes, slot_of, code):
    """Emit instructions for a node and append to the shared list."""
    node = nodes[node_id]
    op = node['op']
    if op == 'int':
        code.append(['const', node['value']])
    elif op == 'name':
        code.append(['load', slot_of[node['binding']]])
    elif op in ('add', 'sub', 'mul'):
        emit(node['operands'][0], nodes, slot_of, code)
        emit(node['operands'][1], nodes, slot_of, code)
        code.append([op, node_id])
    elif op == 'sum':
        emit(node['operands'][0], nodes, slot_of, code)
        code.append(['sum', node_id])
    elif op in ('map', 'filter'):
        emit(node['operands'][0], nodes, slot_of, code)
        path = node['path']
        slot = len(slot_of)
        slot_of[path] = slot
        begin = ['begin', op, slot, None]
        code.append(begin)
        if op == 'map':
            emit(node['operands'][1], nodes, slot_of, code)
        else:
            emit(node['operands'][1], nodes, slot_of, code)
            emit(node['operands'][2], nodes, slot_of, code)
            code.append(['gt'])
        begin[3] = len(code)
        code.append(['end'])
    elif op == 'hole':
        code.append(['hole', node['label']])
