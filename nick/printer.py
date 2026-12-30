import sys


LEVEL = {'int': 3, 'name': 3, 'hole': 3, 'neg': 3, 'mul': 2, 'add': 1, 'sub': 1, 'filter': 0, 'map': 0, 'sum': 0, 'count': 0}
SIGN = {'gt': '>', 'lt': '<', 'ge': '>=', 'le': '<=', 'eq': '==', 'ne': '!='}

def print_function(f):
    nodes = {n['id']: n for n in f['nodes']}

    def text(node_id, level):
        node = nodes[node_id]
        s = render(node)
        return '(' + s + ')' if level > LEVEL[node['op']] else s

    def render(node):
        op = node['op']
        if op in ('int', 'name'):
            return str(node['value']) if op == 'int' else node['display']['name']
        if op == 'mul':
            return text(node['operands'][0], 2) + ' * ' + text(node['operands'][1], 3)
        if op in ('add', 'sub'):
            op_text = '+' if op == 'add' else '-'
            return text(node['operands'][0], 1) + ' ' + op_text + ' ' + text(node['operands'][1], 2)
        if op == 'neg':
            inner = nodes[node['operands'][0]]
            if inner['op'] == 'int' and inner['value'] >= 0:      # -7 would be read as a literal
                return '-(' + str(inner['value']) + ')'
            return '-' + text(inner['id'], 3)
        if op in ('filter', 'map', 'sum', 'count'):
            if op == 'filter':
                return text(node['operands'][0], 0) + ' |> filter(' + node['display']['var'] + ' => ' + text(node['operands'][1], 1) + ' ' + SIGN[node['cmp']] + ' ' + text(node['operands'][2], 1) + ')'
            if op == 'map':
                return text(node['operands'][0], 0) + ' |> map(' + node['display']['var'] + ' => ' + text(node['operands'][1], 1) + ')'
            return text(node['operands'][0], 0) + ' |> ' + op
        if op == 'hole':
            return '?' + node['label']
        return ''

    return f"fn {f['name']}({f['display']['param']}: {f['param_type']}) -> {f['return_type']} =\n    {text(f['root'], 0)}\n"

def print_graph(graph):
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old, 10000 + 5 * sum(len(f['nodes']) for f in graph['functions'])))
    try:
        return '\n'.join(print_function(f) for f in graph['functions'])
    finally:
        sys.setrecursionlimit(old)
