Fixes. Definitions: keep `self.next_id = 1`. In publish: `previous = self.snapshots[-1]['definitions']`; for every function: `if name in previous: definitions[name] = previous[name]`, else `definitions[name] = f'F{self.next_id}'` and `self.next_id += 1`. Nothing else, no while loop. The new dict starts empty, so names that are gone disappear.
Drafts: the key of `self.drafts` must be the id text `'D1'`, the same that add_draft returns.
snapshot: `if revision not in range(len(self.snapshots)): raise KeyError(revision)`.
