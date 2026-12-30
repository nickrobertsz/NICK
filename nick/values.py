from nick.model import I32_MIN, I32_MAX

def check_value(value, type_):
    if type_ == 'i32':
        if type(value) is not int or bool is type(value):
            return 'not an int'
        if value < I32_MIN or value > I32_MAX:
            return 'out of range'
        return None
    if type_ == '[i32]':
        if type(value) is not list:
            return 'not a list'
        for i, v in enumerate(value):
            if check_value(v, 'i32') is not None:
                return f'bad element at index {i}'
        return None
    if type_ in ('Duration<s>', 'Duration<ms>', 'Duration<us>'):
        if not isinstance(value, dict) or set(value.keys()) != {'count', 'unit'}:
            return 'not a duration'
        if check_value(value['count'], 'i32') is not None:
            return 'bad count'
        if value['unit'] != type_.split('<')[1].split('>')[0]:
            return 'bad unit'
        return None
    return 'unknown type'
