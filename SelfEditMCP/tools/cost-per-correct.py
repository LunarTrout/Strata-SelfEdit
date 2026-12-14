import json, glob, os

rows = []
for f in glob.glob('trials/*/result.json'):
    tid = os.path.basename(os.path.dirname(f))
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    legs = []
    groups = []
    if isinstance(d.get('pairs'), list):
        for pair in d['pairs']:
            groups.append((pair.get('base'), pair.get('candidate')))
    elif isinstance(d.get('baseline'), list):
        for b in d['baseline']:
            groups.append((b.get('base'), b.get('candidate')))
    for entry in (d.get('pairs') or d.get('baseline') or []):
        if not isinstance(entry, dict):
            continue
        verdict = str(entry.get('verdict', '')).lower()
        if verdict not in ('pass', 'fail'):
            continue
        for side_name in ('base', 'candidate'):
            L = entry.get(side_name)
            if not isinstance(L, dict):
                continue
            tok = (L.get('usage') or {}).get('completion_tokens')
            if tok is None:
                continue
            legs.append((('base' if side_name == 'base' else 'cand'), int(tok), verdict == 'pass'))
    if legs:
        rows.append((tid, legs))

def agg(sel):
    toks = [t for _, t, v in sel if v]
    all_t = [t for _, t, _ in sel]
    n_pass = len(toks)
    n_all = len(sel)
    cost = sum(all_t) / max(1, n_pass)
    return n_pass, n_all, sum(all_t), cost

print('trials with usable legs:', len(rows))
tot_base = [0, 0, 0]
tot_cand = [0, 0, 0]
for tid, legs in rows:
    b = agg([l for l in legs if l[0] == 'base'])
    c = agg([l for l in legs if l[0] == 'cand'])
    tot_base = [tot_base[0] + b[0], tot_base[1] + b[1], tot_base[2] + b[2]]
    tot_cand = [tot_cand[0] + c[0], tot_cand[1] + c[1], tot_cand[2] + c[2]]

for name, t in (('base', tot_base), ('cand', tot_cand)):
    p, n, toks = t
    print(name, 'passes=%d/%d' % (p, n), 'tokens=%d' % toks, 'cost_per_correct=%.0f' % (toks / max(1, p)))