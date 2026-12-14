import json

d = json.load(open('trials/cedeea97d4c3d3e031c8cfe3/result.json', encoding='utf-8'))
for e in d.get('baseline', []):
    print('==', e.get('case'), e.get('verdict'))
    for gr in e.get('base_graders') or e.get('graders') or []:
        print('  ', gr.get('id'), gr.get('passed'), str(gr.get('detail'))[:200].replace('\n', ' | '))
    content = (e.get('base') or {}).get('content') or ''
    lines = [x.strip() for x in content.splitlines() if x.strip()]
    print('   last line:', repr(lines[-1][:120]) if lines else None)