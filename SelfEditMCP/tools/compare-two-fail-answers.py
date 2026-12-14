import json, os, sys

tid = '85ac8fa2be82f775ea926dca'
out = []
for name in ('transition-a', 'transition-b'):
    p = os.path.join('trials', tid, name + '.base.json')
    if not os.path.exists(p):
        out.append((name, 'missing'))
        continue
    d = json.load(open(p, encoding='utf-8'))
    files = d.get('files') or {}
    ans = None
    for k in files:
        if 'answer' in str(k):
            ans = files[k]
            break
    if isinstance(ans, dict):
        ans = ans.get('content')
    out.append((name, str(ans)[:300] if ans else 'no-answer-key:' + ','.join(list(files)[:6])))
for name, val in out:
    print(name, '::', val)
    print('---')