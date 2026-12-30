import copy


class Stale(Exception):
    pass


class Store:
    def __init__(self):
        self.current = 0
        self.snapshots = [({'revision': 0, 'source': '', 'graph': {'functions': []}, 'definitions': {}})]
        self.drafts = {}
        self.next_id = 1
        self.draft_next = 1

    def publish(self, base, source, graph):
        if base != self.current:
            raise Stale
        self.current += 1
        previous = self.snapshots[-1]['definitions']
        new_defs = {}
        for i, fn in enumerate(graph['functions'], start=1):
            name = fn['name']
            if name in previous:
                new_defs[name] = previous[name]
            else:
                new_defs[name] = f'F{self.next_id}'
                self.next_id += 1
        self.snapshots.append({'revision': self.current, 'source': source, 'graph': copy.deepcopy(graph), 'definitions': new_defs})
        return self.current

    def snapshot(self, revision):
        if revision not in range(len(self.snapshots)):
            raise KeyError(revision)
        return copy.deepcopy(self.snapshots[revision])

    def add_draft(self, base, source, diagnostics):
        id_text = f'D{self.draft_next}'
        self.drafts[id_text] = {'draft': id_text, 'base': base, 'source': source, 'diagnostics': copy.deepcopy(diagnostics)}
        self.draft_next += 1
        return id_text

    def draft(self, id):
        if id not in self.drafts:
            raise KeyError
        return copy.deepcopy(self.drafts[id])
