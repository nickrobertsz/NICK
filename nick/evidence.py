import copy

KINDS = ('test', 'measurement', 'proof', 'assumption')


class Evidence:
    def __init__(self):
        self._records = []
        self._next_id = 1

    def record(self, kind, subject, revision, outcome, tool, conditions, dependencies=()):
        if kind not in KINDS:
            raise ValueError(kind)
        rec = {
            'id': f'V{self._next_id}',
            'kind': kind,
            'subject': subject,
            'revision': revision,
            'outcome': outcome,
            'tool': tool,
            'conditions': copy.deepcopy(conditions),
            'dependencies': list(copy.deepcopy(dependencies)),
            'stale': False,
        }
        self._records.append(rec)
        self._next_id += 1
        return rec['id']

    def invalidate(self, revision, subjects=None):
        changed = []
        for rec in self._records:
            if rec['revision'] < revision and not rec['stale']:
                if subjects is None or rec['subject'] in subjects:
                    rec['stale'] = True
                    changed.append(rec['id'])
        return changed

    def all(self):
        return [copy.deepcopy(r) for r in self._records]

    def counts(self):
        counts = {
            'test': 0,
            'measurement': 0,
            'proof': 0,
            'assumption': 0,
            'stale': 0,
        }
        for rec in self._records:
            if rec['stale']:
                counts['stale'] += 1
            else:
                counts[rec['kind']] += 1
        return counts

