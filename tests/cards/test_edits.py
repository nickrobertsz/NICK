from trees import eq
from nick.edits import splice
e = lambda a, b, t: {'span':[a,b],'replace':t}
eq(splice('hello world',[e(0,5,'bye'),e(6,11,'moon!!')]), {'ok':True,'source':'bye moon!!'}); L = [e(6,11,'W'),e(0,5,'H')]; eq(splice('hello world',L), {'ok':True,'source':'H W'}); eq(L, [e(6,11,'W'),e(0,5,'H')])
eq(splice('é = x',[e(5,6,'yy')]), {'ok':True,'source':'é = yy'}); eq(splice('abcde',[e(0,3,'X'),e(3,5,'Y')]), {'ok':True,'source':'XY'}); eq(splice('ab',[]), {'ok':True,'source':'ab'})
eq(splice('abcdef',[e(0,1,'z'),e(4,6,'p'),e(2,5,'q')]), {'ok':False,'code':'CONFLICT','edits':[1,2]}); eq(splice('abc',[e(1,2,'x'),e(1,2,'x')]), {'ok':False,'code':'CONFLICT','edits':[0,1]}); eq(splice('abc',[e(1,1,'x'),e(1,1,'y')])['code'], 'CONFLICT'); eq(splice('abcdef',[e(0,6,'x'),e(2,3,'y')])['edits'], [0,1])
eq(splice('abc',[e(0,1,'x'),e(2,9,'y')]), {'ok':False,'code':'BAD_SPAN','edits':[1]}); eq(splice('abc',[e(2,1,'x')])['code'], 'BAD_SPAN'); eq(splice('abc',[e(-1,1,'x')])['code'], 'BAD_SPAN')
