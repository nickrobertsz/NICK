from trees import eq
from nick.store import Store, Stale
G = lambda *n: {'functions': [{'name': x} for x in n]}
s = Store(); eq(s.current, 0); eq(s.snapshot(0), {'revision':0,'source':'','graph':{'functions':[]},'definitions':{}})
g = G('a','b'); eq(s.publish(0,'one',g), 1); g['functions'].clear(); eq(s.snapshot(1), {'revision':1,'source':'one','graph':G('a','b'),'definitions':{'a':'F1','b':'F2'}})
eq(s.publish(1,'two',G('b','c')), 2); eq(s.snapshot(2)['definitions'], {'b':'F2','c':'F3'}); eq(s.snapshot(1)['source'], 'one')
for bad in (0, 1, 3, None):
    try: s.publish(bad,'x',G('z'))
    except Stale: pass
    else: raise AssertionError('Stale expected')
eq(s.current, 2); eq(s.publish(2,'three',G('a','c')), 3); eq(s.snapshot(3)['definitions'], {'a':'F4','c':'F3'}, 'a was gone in revision 2, so it is a new definition')
d = [{'code':'X'}]; eq((s.add_draft(3,'bad',d), s.add_draft(3,'bad2',[])), ('D1','D2')); d.clear(); eq(s.draft('D1'), {'draft':'D1','base':3,'source':'bad','diagnostics':[{'code':'X'}]}); eq(s.current, 3)
s.snapshot(3)['definitions'].clear(); s.draft('D1')['diagnostics'].clear(); eq((len(s.snapshot(3)['definitions']), len(s.draft('D1')['diagnostics'])), (2, 1), 'copies')
for f, k in ((s.snapshot, 9), (s.draft, 'D9')):
    try: f(k)
    except KeyError: pass
    else: raise AssertionError('KeyError expected')
eq(Store().snapshot(0)['definitions'], {}); eq(Store().current, 0)
