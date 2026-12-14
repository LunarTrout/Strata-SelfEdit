import json

d = json.load(open('trials/032d80cdbd' + '', encoding='utf-8')) if False else None
import glob
target = [f for f in glob.glob('trials/*/result.json') if f.startswith('trials/032d80cdbd')]
print(target[:2])
for f in target[:1]:
    d = json.load(open(f, encoding='utf-8'))
    for e in (d.get('pairs') or d.get('baseline') or []):
        if isinstance(e, dict) and e.get('case') in ('word_sorting-1', 'web_of_lies-1'):
            print('---', e.get('case'), e.get('verdict'))
            for side in ('base', 'candidate'):
                L = e.get(side) or {}
                g = e.get(side + '_graders') or e.get('graders') or []
                print(side, 'content head:', (L.get('content') or '')[:120].replace('\n', ' | '))
                for gr in g:
                    print('  grader', gr.get('id'), gr.get('passed'), str(gr.get('detail'))[:160].replace('\n', ' | '))