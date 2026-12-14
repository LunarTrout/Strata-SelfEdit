import json
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\trials\logic-fork\ledger-182.json'
d = json.load(open(p, encoding='utf-8-sig'))
for k, v in d.items():
    if isinstance(v, str):
        print(k, 'str len', len(v), repr(v[:150]))
    elif isinstance(v, list):
        print(k, 'list len', len(v))
    else:
        print(k, type(v).__name__, str(v)[:100])