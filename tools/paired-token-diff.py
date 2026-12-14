import json, glob, os, statistics

base_tok, cand_tok = [], []
for f in glob.glob('trials/*/result.json'):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    for e in (d.get('pairs') or []):
        if not isinstance(e, dict) or 'candidate' not in e:
            continue
        b = (e.get('base') or {}).get('usage') or {}
        c = (e.get('candidate') or {}).get('usage') or {}
        bt, ct = b.get('completion_tokens'), c.get('completion_tokens')
        if bt and ct:
            base_tok.append(int(bt))
            cand_tok.append(int(ct))

print('paired legs:', len(base_tok))
if base_tok:
    print('base mean=%.0f median=%.0f' % (statistics.mean(base_tok), statistics.median(base_tok)))
    print('cand mean=%.0f median=%.0f' % (statistics.mean(cand_tok), statistics.median(cand_tok)))
    diffs = [c - b for b, c in zip(base_tok, cand_tok)]
    sd = statistics.pstdev(diffs)
    mean_d = statistics.mean(diffs)
    print('paired diff mean=%.1f sd=%.1f' % (mean_d, sd))
    if sd:
        print('MDE at 80% power (approx) = %.1f tokens' % (2.8 * sd / (len(diffs) ** 0.5)))