from nick.model import diag


def blockers(diagnostics, graph, mode, proposals=()):
    out = list(diagnostics)
    if mode == 'release' and graph is not None:
        for gf in graph['functions']:
            for gn in gf['nodes']:
                if gn['op'] == 'hole':
                    out.append(diag('UNRESOLVED_HOLE', gf['name'], gn['display']['span'], gn['type'], '?' + gn['label']))
    if mode == 'release':
        for p in proposals:
            if p['contract'] and not p['accepted']:
                out.append(diag('UNCONFIRMED_PROPOSAL', p['target'], [0, 0], 'an accepted or withdrawn proposal', p['id']))
    return sorted(out, key=lambda d: (d['span'][0], d['code']))
