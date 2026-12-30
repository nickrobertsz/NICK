import json


def build_graph(module):
    nodes = []
    functions = []
    for function in module['functions']:
        gfunction = {
            'name': function['name'],
            'param_type': function['param_type'],
            'return_type': function['return_type'],
            'root': None,
            'nodes': [],
            'display': {
                'param': function['param'],
                'span': function['span'],
            },
        }
        gfunction['root'] = _add_node(function['body'], gfunction['nodes'])
        functions.append(gfunction)
    return {'functions': functions}


def _add_node(node, nodes):
    if node['op'] in ('add', 'sub', 'mul'):
        left = _add_node(node['left'], nodes)
        right = _add_node(node['right'], nodes)
        operands = [left, right]
    elif node['op'] in ('sum', 'count'):
        source = _add_node(node['source'], nodes)
        operands = [source]
    elif node['op'] == 'neg':
        operand = _add_node(node['operand'], nodes)
        operands = [operand]
    elif node['op'] in ('filter', 'map'):
        source = _add_node(node['source'], nodes)
        if node['op'] == 'filter':
            left = _add_node(node['left'], nodes)
            right = _add_node(node['right'], nodes)
            operands = [source, left, right]
        else:
            body = _add_node(node['body'], nodes)
            operands = [source, body]
    elif node['op'] in ('int', 'name'):
        operands = []
    else:
        operands = []
    gnode = {
        'id': f"n{len(nodes) + 1}",
        'op': node['op'],
        'type': node['type'],
        'operands': operands,
        'display': {'span': node['span']},
    }
    if node['op'] == 'int':
        gnode['value'] = node['value']
    elif node['op'] == 'name':
        gnode['binding'] = node.get('binding')
        gnode['display']['name'] = node.get('name')
    elif node['op'] in ('filter', 'map', 'sum', 'count'):
        gnode['path'] = node.get('path')
    elif node['op'] == 'hole':
        gnode['label'] = node.get('label')
    if node['op'] == 'filter':
        gnode['cmp'] = node['cmp']
    if node['op'] in ('filter', 'map'):
        gnode['display']['var'] = node.get('var')
    nodes.append(gnode)
    return gnode['id']


def serialize(graph):
    def _meaning(x):
        if isinstance(x, dict):
            return {k: _meaning(v) for k, v in x.items() if k != 'display'}
        if isinstance(x, list):
            return [_meaning(v) for v in x]
        return x
    return json.dumps(_meaning(graph), sort_keys=True, separators=(',', ':'))


def find_node(graph, function_name, node_id):
    for function in graph['functions']:
        if function['name'] == function_name:
            for node in function['nodes']:
                if node['id'] == node_id:
                    return node
    return None
