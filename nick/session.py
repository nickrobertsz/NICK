"""Agent session: revisions, drafts, repairs by reference, holes, evidence. The compiler below it is a pure function; every identity is added here.
A request is refused (status 'rejected') when its session, base or reference is missing, foreign or stale. Nothing is published unless the whole module checks."""
import copy
import uuid

from nick import VERSION
from nick.compiler import compile_source
from nick.edits import splice
from nick.evidence import Evidence
from nick.graph import find_node, serialize
from nick.help import advise
from nick.model import SourceError, diag
from nick.parser import parse_expression
from nick.printer import print_graph
from nick.repairs import suggest
from nick.runner import run
from nick.store import Store

TOOL = 'nick ' + VERSION
POLICY = 'checked signed 32-bit integers, sequential reference execution'
RULES = {
    'UNSUPPORTED_SYNTAX': 'The text must follow the grammar of the v0.0.2 profile; nothing is ignored.',
    'LITERAL_RANGE': 'Integer literals go from -2147483648 through 2147483647.',
    'UNKNOWN_STAGE': 'A pipeline stage is filter, map, sum or count.',
    'UNBOUND_NAME': 'A name must be the parameter of the function or the variable of an enclosing lambda.',
    'SHADOWED_NAME': 'A lambda variable must not reuse a name that is active.',
    'DUPLICATE_FUNCTION': 'Function names are unique in a module.',
    'DUPLICATE_HOLE': 'Hole labels are unique in a module.',
    'TYPE_MISMATCH': 'Types must match exactly; there are no implicit conversions.',
    'UNIT_MISMATCH': 'Durations with different units are different types; there is no implicit conversion.',
}


class Reject(Exception):
    def __init__(self, code, detail, **more):
        super().__init__(code)
        self.reply = {'status': 'rejected', 'code': code, 'detail': detail, **more}


class Session:
    def __init__(self, session_id=None):
        self.id = session_id or uuid.uuid4().hex
        self.store = Store()
        self.evidence = Evidence()
        self.errors, self.repairs, self.proposals = {}, {}, {}
        self.deferred, self.acceptances = set(), []

    # ---- requests

    def request(self, command, session=None, base=None, draft=None, **args):
        """One command with its envelope. Returns a dict; never raises for a bad request."""
        try:
            if session is None or base is None:
                raise Reject('MISSING_REFERENCE', 'a request needs its session and its base revision')
            if session != self.id:
                raise Reject('FOREIGN_REFERENCE', 'this request belongs to another session')
            if type(base) is not int or base != self.store.current:
                raise Reject('STALE', f'the request expects revision {base}, the current one is {self.store.current}')
            if type(command) is not str:
                raise Reject('BAD_REQUEST', 'the command is a text')
            words = command.split()
            handler = self.HANDLERS.get(' '.join(words[:2])) or self.HANDLERS.get(words[0] if words else '')
            if not handler:
                raise Reject('UNKNOWN_COMMAND', command)
            return {'session': self.id, 'base': base, **copy.deepcopy(handler(self, command, words, draft, args))}
        except Reject as r:
            return {'session': self.id, **r.reply}

    def _only(self, args, *names, optional=()):
        missing = [n for n in names if n not in args]
        extra = [n for n in args if n not in names and n not in optional]
        if missing or extra:
            raise Reject('BAD_REQUEST', f'missing: {missing}, not known: {extra}')

    def _submit(self, command, words, draft, args):
        self._only(args, 'source')
        if type(args['source']) is not str:
            raise Reject('BAD_REQUEST', 'source is a text')
        return self._propose_source(args['source'])

    def _inspect(self, command, words, draft, args):
        if draft is not None:
            d = self._draft(draft)
            return {'status': 'ok', 'kind': 'draft', 'draft': draft, 'read_only': True, 'text': d['source']}
        return {'status': 'ok', 'kind': 'snapshot', 'revision': self.store.current, 'read_only': True, 'text': print_graph(self._now()['graph'])}

    def _query(self, command, words, draft, args):
        holes = [{'hole': n['label'], 'function': f['name'], 'expected': n['type'], 'inputs': self._visible(f, n['id']),
                  'deferred': n['label'] in self.deferred, 'blocks': ['release']} for f, n in self._holes()]
        return {'status': 'ok', 'unresolved': holes}

    def _explain(self, command, words, draft, args):
        e = self.errors.get(words[1]) if len(words) == 2 else None
        if not e:
            raise Reject('UNKNOWN_REFERENCE', command)
        text = self._draft(e['draft'])['source'].encode('utf-8', 'surrogatepass')[:e['span'][0]].decode('utf-8', 'surrogatepass')
        return {'status': 'ok', 'diagnostic': e, 'line': text.count('\n') + 1, 'column': len(text) - (text.rfind('\n') + 1) + 1, 'rule': RULES[e['code']],
                'repairs': [self.repairs[r] for r in e['repairs']],
                'assumptions': ['A suggested spelling is not proof of what the author meant.'] if e['repairs'] else []}

    def _apply(self, command, words, draft, args):
        ids = words[1:]
        found = [self.repairs.get(i) for i in ids]
        if not ids or None in found:
            raise Reject('UNKNOWN_REFERENCE', command)
        drafts = {r['draft'] for r in found}
        if len(drafts) != 1 or (draft is not None and draft not in drafts):
            raise Reject('FOREIGN_REFERENCE', 'all repairs of one command must belong to the same draft')
        d = self._draft(drafts.pop())
        if d['base'] != self.store.current:
            raise Reject('STALE', f"{' '.join(ids)} needs revision {d['base']}, the current one is {self.store.current}")
        reply = self._propose_source(self._splice(d['source'], [{'span': r['span'], 'replace': r['replace']} for r in found]))
        if reply['status'] == 'published':
            self.acceptances.append({'accepted': ids, 'by': args.get('by', 'session author'), 'revision': reply['revision']})
        return reply

    def _defer(self, command, words, draft, args):
        self._hole(words)
        self.deferred.add(words[1])
        return {'status': 'deferred', 'hole': words[1], 'release_eligible': False}

    def _resolve(self, command, words, draft, args):
        f, n = self._hole(words[:2])
        text = command.split(None, 2)[2] if len(words) > 2 else ''
        return self._replace([(n['display']['span'], text)], wrap=n['id'] != f['root'], resolving=True)

    def _edit(self, command, words, draft, args):
        """edits: [{'node': 'compute/n7', 'replace': 'x + 1'}, ...], all or nothing. Node ids are those of the current graph."""
        self._only(args, 'edits')
        if type(args['edits']) is not list or not args['edits'] or any(type(e) is not dict or set(e) != {'node', 'replace'} or not all(type(v) is str for v in e.values()) for e in args['edits']):
            raise Reject('BAD_REQUEST', 'edits is a list of {node, replace} with texts')
        graph, out = self._now()['graph'], []
        for e in args['edits']:
            name, _, node = e['node'].partition('/')
            n = find_node(graph, name, node)
            if not n:
                raise Reject('UNKNOWN_REFERENCE', e['node'])
            out.append((n['display']['span'], e['replace']))
        return self._replace(out, wrap=True)

    def _plan(self, command, words, draft, args):
        s, records = self._now(), [r for r in self.evidence.all() if not r['stale']]
        checks = [{'function': name, 'definition': d, 'check': 'test', 'results': sum(r['kind'] == 'test' and r['subject'] == name for r in records)} for name, d in s['definitions'].items()]
        return {'status': 'ok', 'checks': checks, 'missing': [c['function'] for c in checks if not c['results']], 'counts': self.evidence.counts(),
                'blockers': self._compile(s['source'], 'release')['diagnostics']}

    def _build(self, command, words, draft, args):
        self._only(args, 'mode')
        if args['mode'] not in ('development', 'release'):
            raise Reject('BAD_REQUEST', 'mode is development or release')
        r = self._compile(self._now()['source'], args['mode'])
        if not r['ok']:
            return {'status': 'blocked', 'mode': args['mode'], 'revision': self.store.current, 'diagnostics': r['diagnostics']}
        return {'status': 'built', 'mode': args['mode'], 'revision': self.store.current, 'artifact': r['artifact']}

    def _run(self, command, words, draft, args):
        self._only(args, 'function', 'input')
        return {'revision': self.store.current, **run(self._artifact(), args['function'], args['input'])}

    def _test(self, command, words, draft, args):
        """Runs the real instruction stream and records what happened, also when it failed."""
        self._only(args, 'function', 'input', 'expected')
        got = run(self._artifact(), args['function'], args['input'])
        if got.get('code') == 'UNKNOWN_FUNCTION':
            raise Reject('UNKNOWN_REFERENCE', args['function'])
        good = got == args['expected'] if isinstance(args['expected'], dict) and 'status' in args['expected'] else got == {'status': 'ok', 'value': args['expected']}
        i = self.evidence.record('test', args['function'], self.store.current, 'pass' if good else 'fail', TOOL,
                                 {'input': args['input'], 'expected': args['expected'], 'actual': got, 'mode': 'development', 'numerical_policy': POLICY},
                                 [self._now()['definitions'][args['function']]])
        return {'status': 'recorded', 'evidence': i, 'outcome': 'pass' if good else 'fail', 'actual': got}

    def _evidence(self, command, words, draft, args):
        return {'status': 'ok', 'records': self.evidence.all(), 'counts': self.evidence.counts(), 'accepted': self.acceptances}

    def _assume(self, command, words, draft, args):
        self._only(args, 'function', 'statement', 'by')
        return {'status': 'recorded', 'evidence': self.evidence.record('assumption', args['function'], self.store.current, args['statement'], args['by'], {})}

    def _propose(self, command, words, draft, args):
        self._only(args, 'target', 'statement', 'contract', 'by')
        i = f'P{len(self.proposals) + 1:03}'
        self.proposals[i] = {'id': i, 'origin': 'proposed', 'accepted': False, **args}
        return {'status': 'recorded', 'proposal': i}

    def _accept(self, command, words, draft, args):
        self._only(args, 'by')
        p = self.proposals.get(words[1]) if len(words) == 2 else None
        if not p:
            raise Reject('UNKNOWN_REFERENCE', command)
        p.update(accepted=True, origin='declared', accepted_by=args['by'], revision=self.store.current)
        return {'status': 'accepted', 'proposal': p}

    HANDLERS = {'submit': _submit, 'inspect generated_source': _inspect, 'query unresolved': _query, 'explain': _explain, 'apply': _apply, 'defer': _defer,
                'resolve': _resolve, 'edit': _edit, 'plan verification': _plan, 'build': _build, 'run': _run, 'test': _test, 'evidence': _evidence,
                'assume': _assume, 'propose': _propose, 'accept': _accept}

    # ---- parts

    def _now(self):
        return self.store.snapshot(self.store.current)

    def _draft(self, i):
        try:
            return self.store.draft(i)
        except KeyError:
            raise Reject('UNKNOWN_REFERENCE', str(i)) from None

    def _holes(self):
        return [(f, n) for f in self._now()['graph']['functions'] for n in f['nodes'] if n['op'] == 'hole']

    def _hole(self, words):
        for f, n in self._holes():
            if len(words) == 2 and n['label'] == words[1]:
                return f, n
        raise Reject('UNKNOWN_REFERENCE', ' '.join(words))

    def _compile(self, source, mode='development'):
        return compile_source(source, mode, list(self.proposals.values()))

    def _artifact(self):
        r = self._compile(self._now()['source'])
        if not r['ok']:
            raise Reject('NOTHING_PUBLISHED', 'there is no published module')
        return r['artifact']

    def _splice(self, source, edits):
        r = splice(source, edits)
        if not r['ok']:
            raise Reject(r['code'], 'the replacements touch the same place; nothing was changed', edits=r['edits'])
        return r['source']

    def _visible(self, f, wanted):
        """Names that can be used where this node stands, with their types."""
        nodes, todo = {n['id']: n for n in f['nodes']}, [(f['root'], {f['display']['param']: f['param_type']})]
        while todo:
            i, names = todo.pop()
            if i == wanted:
                return names
            n = nodes[i]
            for k, o in enumerate(n['operands']):
                todo.append((o, {**names, n['display']['var']: 'i32'} if k and n['op'] in ('filter', 'map') else names))
        return {}

    def _replace(self, parts, wrap, resolving=False):
        """Every replacement must be one whole expression by itself, so that it cannot close a bracket or start another function."""
        source, edits, bad = self._now()['source'], [], None
        for span, text in parts:
            try:
                node = parse_expression(text)
                atom = node['op'] in ('int', 'name', 'hole')
                if resolving and node['op'] == 'hole':
                    bad = bad or (span, diag('UNSUPPORTED_SYNTAX', 'module', node['span'], 'an expression', '?' + node['label']))
            except SourceError as e:
                atom = False
                if e.diagnostic['code'] != 'UNKNOWN_STAGE':
                    bad = bad or (span, e.diagnostic)
            edits.append({'span': span, 'replace': f'({text})' if wrap and not atom else text})
        new = self._splice(source, edits)
        if bad:
            shift = bad[0][0] + (1 if wrap else 0) + sum(len(e['replace'].encode('utf-8', 'surrogatepass')) - (e['span'][1] - e['span'][0]) for e in edits if e['span'][0] < bad[0][0])
            d = bad[1]
            return self._blocked(new, [diag(d['code'], 'replacement', [d['span'][0] + shift, d['span'][1] + shift], d['expected'], d['actual'])])
        return self._propose_source(new)

    def _propose_source(self, source):
        r = self._compile(source)
        if not r['ok']:
            return self._blocked(source, r['diagnostics'])
        before = serialize(self._now()['graph'])
        revision = self.store.publish(self.store.current, source, r['graph'])
        stale = self.evidence.invalidate(revision) if serialize(r['graph']) != before else []
        labels = {n['label'] for _, n in self._holes()}
        self.deferred &= labels
        return {'status': 'published', 'revision': revision, 'unresolved': sorted(labels), 'stale_evidence': stale, 'definitions': self._now()['definitions']}

    def _blocked(self, source, diagnostics):
        base = self.store.current
        draft = self.store.add_draft(base, source, diagnostics)
        out, repairs = [], []
        for d in diagnostics:
            e = {'id': f'E{len(self.errors) + 1:03}', 'base': base, 'draft': draft, **d, 'repairs': []}
            advice = advise(d, source)
            if advice:
                e['help'] = advice
            word = suggest(d['actual']) if d['code'] == 'UNKNOWN_STAGE' else None
            if word:
                r = {'id': f'R{len(self.repairs) + 1:03}', 'draft': draft, 'target': d['target'], 'span': d['span'], 'replace': word, 'requires': f'{draft}@{base}',
                     'cost': 'one token replacement', 'origin': 'derived', 'intent_confirmed': False}
                self.repairs[r['id']] = r
                e['repairs'].append(r['id'])
                repairs.append(r)
            self.errors[e['id']] = e
            out.append(e)
        return {'status': 'blocked', 'draft': draft, 'diagnostics': out, 'repairs': repairs}
