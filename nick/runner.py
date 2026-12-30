from nick import arith
from nick.values import check_value
import operator

COMPARE = {'gt': operator.gt, 'lt': operator.lt, 'ge': operator.ge, 'le': operator.le, 'eq': operator.eq, 'ne': operator.ne}


def run(artifact, name, value):
    try:
        return execute(artifact, name, value)
    except MemoryError:
        return {'status': 'error', 'code': 'RESOURCE_EXHAUSTED', 'detail': 'out of memory'}


def execute(artifact, name, value):
    functions = artifact['functions']
    if name not in functions:
        return {'status': 'error', 'code': 'UNKNOWN_FUNCTION', 'detail': name}
    f = functions[name]
    problem = check_value(value, f['param_type'])
    if problem is not None:
        return {'status': 'error', 'code': 'BAD_INPUT', 'detail': problem}
    slots = [None] * f['slots']
    slots[0] = value
    stack = []
    frames = []
    pc = 0
    while True:
        instr = f['code'][pc]
        if instr[0] == 'const':
            stack.append(instr[1])
            pc += 1
        elif instr[0] == 'load':
            stack.append(slots[instr[1]])
            pc += 1
        elif instr[0] == 'begin':
            kind = instr[1]
            slot = instr[2]
            end = instr[3]
            lst = stack.pop()
            if not lst:
                stack.append([])
                pc = end + 1
            else:
                frame = {'kind': kind, 'items': lst, 'index': 0, 'out': [], 'slot': slot, 'start': pc + 1}
                frames.append(frame)
                slots[slot] = lst[0]
                pc += 1
        elif instr[0] == 'end':
            frame = frames[-1]
            result = stack.pop()
            if frame['kind'] == 'map':
                frame['out'].append(result)
            else:
                if result:
                    frame['out'].append(frame['items'][frame['index']])
            frame['index'] += 1
            if frame['index'] < len(frame['items']):
                slots[frame['slot']] = frame['items'][frame['index']]
                pc = frame['start']
            else:
                frames.pop()
                stack.append(frame['out'])
                pc += 1
        elif instr[0] in ('add', 'sub', 'mul'):
            id_ = instr[1]
            right = stack.pop()
            left = stack.pop()
            operation = {'add': arith.add, 'sub': arith.sub, 'mul': arith.mul}[instr[0]]
            try:
                stack.append(operation(left, right))
            except arith.Overflow:
                return {'status': 'error', 'code': 'OVERFLOW', 'at': id_}
            pc += 1
        elif instr[0] in COMPARE:
            right = stack.pop()
            left = stack.pop()
            stack.append(COMPARE[instr[0]](left, right))
            pc += 1
        elif instr[0] == 'neg':
            try:
                stack.append(arith.neg(stack.pop()))
            except arith.Overflow:
                return {'status': 'error', 'code': 'OVERFLOW', 'at': instr[1]}
            pc += 1
        elif instr[0] == 'sum':
            id_ = instr[1]
            lst = stack.pop()
            try:
                stack.append(arith.total(lst))
            except arith.Overflow:
                return {'status': 'error', 'code': 'OVERFLOW', 'at': id_}
            pc += 1
        elif instr[0] == 'count':
            stack.append(len(stack.pop()))
            pc += 1
        elif instr[0] == 'hole':
            return {'status': 'unresolved', 'code': 'UNRESOLVED_HOLE', 'label': instr[1]}
        elif instr[0] == 'return':
            value = stack.pop()
            if isinstance(value, list):
                value = list(value)
            elif isinstance(value, dict):
                value = dict(value)
            return {'status': 'ok', 'value': value}
        else:
            raise ValueError(instr)
