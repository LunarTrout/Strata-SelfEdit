import hashlib,json,pathlib
a=pathlib.Path('trials/tokens/pair320-fail.csv').read_text(encoding='utf-8'); b=pathlib.Path('trials/tokens/pair320-pass.csv').read_text(encoding='utf-8')
print('identical tokens:', a==b, hashlib.sha256(a.encode()).hexdigest()[:16], hashlib.sha256(b.encode()).hexdigest()[:16])
ta=pathlib.Path('trials/logic-fork/pair_fail.txt').read_text(encoding='utf-8'); tb=pathlib.Path('trials/logic-fork/pair_pass.txt').read_text(encoding='utf-8')
print('prompt text identical:', ta==tb)
sub=json.loads(pathlib.Path('trials/2f416d92647512600f5627fc.json').read_text(encoding='utf-8-sig'))
for g in sub['bundle']['groups']:
    for c in g['cases']:
        if c['id'] in ('probe-0','probe-1'):
            f=(c.get('input') or {}).get('files') or {}
            tj=f.get('task.json','')
            print(c['id'],'task.json chars',len(tj),'sha',hashlib.sha256(tj.encode()).hexdigest()[:16])
            pathlib.Path('trials/logic-fork/task_%s.json'%('fail' if c['id']=='probe-0' else 'pass')).write_text(tj,encoding='utf-8')
