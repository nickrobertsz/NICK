Only `serialize` is wrong; keep build_graph and find_node as they are. Two mistakes: the helper does not go into LISTS, so the nodes keep their `display`; and `functions` must stay a list, not become a dict. Use:
```
def _meaning(x):
    if isinstance(x, dict):
        return {k: _meaning(v) for k, v in x.items() if k != 'display'}
    if isinstance(x, list):
        return [_meaning(v) for v in x]
    return x
```
and `serialize(graph)` returns `json.dumps(_meaning(graph), sort_keys=True, separators=(',', ':'))`.
