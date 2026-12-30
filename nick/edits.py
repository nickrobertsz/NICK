def splice(source, edits):
    src = bytearray(source.encode('utf-8'))
    for i, e in enumerate(edits):
        s, e_ = e['span']
        if not (0 <= s <= e_ <= len(src)):
            return {'ok': False, 'code': 'BAD_SPAN', 'edits': [i]}
    for i in range(len(edits)):
        for j in range(i + 1, len(edits)):
            a = edits[i]['span']
            b = edits[j]['span']
            if a == b or (a[0] < b[1] and b[0] < a[1]):
                return {'ok': False, 'code': 'CONFLICT', 'edits': [i, j]}
    for e in sorted(edits, key=lambda e: e['span'][0], reverse=True):
        s, e_ = e['span']
        src[s:e_] = e['replace'].encode('utf-8')
    return {'ok': True, 'source': src.decode('utf-8')}

