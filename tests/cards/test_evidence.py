from trees import eq
from nick.evidence import Evidence, KINDS
v = Evidence(); z = {'test':0,'measurement':0,'proof':0,'assumption':0,'stale':0}; eq(v.counts(), z); eq(v.all(), [])
c = {'input':[1]}; eq(v.record('test','f',1,'pass','nick 0.0.1',c,('F1',)), 'V1'); c['input'].append(2)
eq(v.all(), [{'id':'V1','kind':'test','subject':'f','revision':1,'outcome':'pass','tool':'nick 0.0.1','conditions':{'input':[1]},'dependencies':['F1'],'stale':False}])
v.record('test','g',1,'fail','t',{}); v.record('assumption','g',2,'noted','t',{}); eq(v.counts(), {**z,'test':2,'assumption':1})
eq(v.invalidate(2,['f']), ['V1']); eq(v.counts(), {**z,'test':1,'assumption':1,'stale':1}); eq(v.invalidate(2), ['V2']); eq(v.invalidate(2), []); eq([r['outcome'] for r in v.all()], ['pass','fail','noted']); eq(v.invalidate(3), ['V3'])
v.all()[0]['stale'] = False; eq(v.counts()['stale'], 3, 'copies'); eq(v.record('proof','f',3,'ok','t',{}), 'V4'); eq(Evidence().all(), [])
try: v.record('guess','f',1,'ok','t',{})
except ValueError: pass
else: raise AssertionError('ValueError expected')
