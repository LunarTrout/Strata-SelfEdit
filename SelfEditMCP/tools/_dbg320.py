import json, pathlib
ex = json.loads(pathlib.Path('trials/logic-fork/traj320_gold_taxonomy.json').read_text(encoding='utf-8'))['examples']
for i, e in enumerate(ex):
    b, d, exp = e[2], e[3], e[4]
    print(i, type(b).__name__, len(b), [type(r).__name__ for r in b] if isinstance(b, list) else None,
          '| exp', type(exp).__name__, len(exp) if isinstance(exp, list) else None)
