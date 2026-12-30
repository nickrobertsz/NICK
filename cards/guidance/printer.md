Operands are node IDS (strings), not nodes. Use this structure and fill in `render`:
```
LEVEL = {'int': 3, 'name': 3, 'hole': 3, 'mul': 2, 'add': 1, 'sub': 1, 'filter': 0, 'map': 0, 'sum': 0}

def print_function(f):
    nodes = {n['id']: n for n in f['nodes']}

    def text(node_id, level):
        node = nodes[node_id]
        s = render(node)
        return '(' + s + ')' if level > LEVEL[node['op']] else s

    def render(node):
        ...   # uses text(node['operands'][0], 2) and so on, returns the text without outer parentheses

    return f"fn {f['name']}({f['display']['param']}: {f['param_type']}) -> {f['return_type']} =\n    {text(f['root'], 0)}\n"

def print_graph(graph):
    return '\n'.join(print_function(f) for f in graph['functions'])
```
int: `str(node['value'])`; name: `node['display']['name']`; hole: `'?' + node['label']`; lambda variable: `node['display']['var']`.
