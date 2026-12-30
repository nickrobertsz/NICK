from nick.values import check_value as c
good = [(0,'i32'),(-2147483648,'i32'),([], '[i32]'),([1,-2],'[i32]'),({'count':5,'unit':'ms'},'Duration<ms>'),({'count':-5,'unit':'s'},'Duration<s>')]
bad = [(2147483648,'i32'),(True,'i32'),(1.0,'i32'),('1','i32'),(None,'i32'),([1],'i32'),((1,),'[i32]'),(1,'[i32]'),([1,True],'[i32]'),([1,2**31],'[i32]'),([[1]],'[i32]'),(5,'Duration<ms>'),({'count':5,'unit':'s'},'Duration<ms>'),({'count':5},'Duration<ms>'),({'count':True,'unit':'ms'},'Duration<ms>'),({'count':2**31,'unit':'ms'},'Duration<ms>'),({'count':5,'unit':'ms','x':1},'Duration<ms>'),(1,'i64')]
for v, t in good: assert c(v, t) is None, f'{v!r} should fit {t}, got {c(v, t)!r}'
for v, t in bad: r = c(v, t); assert isinstance(r, str) and r, f'{v!r} must be refused for {t}, got {r!r}'
r = c([1, 2, 'a', 'b'], '[i32]'); assert '2' in r, f'the text must name index 2: {r!r}'
