import sys
from nick.parser import parse_module
from nick.names import check_names
from nick.checktypes import check_types
from nick.graph import build_graph
from nick.lower import lower
from nick.gate import blockers


def compile_source(source, mode='development', proposals=()):
    if mode not in ('development', 'release'):
        raise ValueError('invalid mode')
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old, 20 * len(source) + 10000))
    try:
        module, diagnostics = parse_module(source)
        graph = None
        if module is not None:
            diagnostics = diagnostics + check_names(module)
            diagnostics = diagnostics + check_types(module)
            graph = build_graph(module)
        errors = len(diagnostics)
        diagnostics = blockers(diagnostics, graph, mode, proposals)     # with the holes of a module that also has errors
        if errors:
            graph = None
        if not diagnostics:
            artifact = lower(graph)
            ok = True
        else:
            artifact = None
            ok = False
        diagnostics = sorted(diagnostics, key=lambda d: (d['span'][0], d['code']))
        return {'ok': ok, 'mode': mode, 'diagnostics': diagnostics, 'graph': graph, 'artifact': artifact}
    finally:
        sys.setrecursionlimit(old)
