from trees import eq
from nick.lexer import tokenize
from nick.model import SourceError
def kt(s): return [(t['kind'], t['text']) for t in tokenize(s)]
eq(kt('fn f(s: i32)->i32=s'), [('fn','fn'),('id','f'),('(','('),('id','s'),(':',':'),('i32','i32'),(')',')'),('->','->'),('i32','i32'),('=','='),('id','s'),('eof','')])
eq(kt('a|>sum=>x>0-1*?H_1'), [('id','a'),('|>','|>'),('sum','sum'),('=>','=>'),('id','x'),('>','>'),('int','0'),('-','-'),('int','1'),('*','*'),('?','?'),('id','H_1'),('eof','')])
eq(kt('Duration<ms>+[]'), [('Duration','Duration'),('<','<'),('id','ms'),('>','>'),('+','+'),('[','['),(']',']'),('eof','')])
eq(tokenize(' ab\n\t12\r'), [{'kind':'id','text':'ab','span':[1,3]},{'kind':'int','text':'12','span':[5,7]},{'kind':'eof','text':'','span':[8,8]}])
eq(kt('summ filterx _ 12ab'), [('id','summ'),('id','filterx'),('id','_'),('int','12'),('id','ab'),('eof','')])
eq(kt(''), [('eof','')])
eq(kt('2147483647 0002147483647')[:2], [('int','2147483647'),('int','0002147483647')])
def bad(s, code, span, actual):
    try: tokenize(s)
    except SourceError as e: d = e.diagnostic; eq((d['code'], d['span'], d['actual'], d['target']), (code, span, actual, 'module'), s[:40])
    else: raise AssertionError(f'no error for {s[:40]!r}')
bad('a 2147483649', 'LITERAL_RANGE', [2, 12], '2147483649'); eq(kt('2147483648 02147483648')[:2], [('int','2147483648'),('int','02147483648')], 'the parser needs it after a minus')
bad('9'*6000, 'LITERAL_RANGE', [0, 6000], '9'*6000)
bad('a | b', 'UNSUPPORTED_SYNTAX', [2, 3], '|')
bad('a é', 'UNSUPPORTED_SYNTAX', [2, 4], 'é')
bad('x 🙂', 'UNSUPPORTED_SYNTAX', [2, 6], '🙂')
bad('a٣', 'UNSUPPORTED_SYNTAX', [1, 3], '٣')
bad('a\u00a0b', 'UNSUPPORTED_SYNTAX', [1, 3], '\u00a0')
bad('a\ud800', 'UNSUPPORTED_SYNTAX', [1, 4], '\ud800')
bad('a // c', 'UNSUPPORTED_SYNTAX', [2, 3], '/')
eq(kt('a>=b<=c==d!=e>f<g=>h=i'), [('id','a'),('>=','>='),('id','b'),('<=','<='),('id','c'),('==','=='),('id','d'),('!=','!='),('id','e'),('>','>'),('id','f'),('<','<'),('id','g'),('=>','=>'),('id','h'),('=','='),('id','i'),('eof','')])
eq(tokenize('count >= -1')[:3], [{'kind':'id','text':'count','span':[0,5]},{'kind':'>=','text':'>=','span':[6,8]},{'kind':'-','text':'-','span':[9,10]}])
bad('a ! b', 'UNSUPPORTED_SYNTAX', [2, 3], '!')
