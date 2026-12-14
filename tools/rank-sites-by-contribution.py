"""Rank intervention sites by contribution relative to measured run-to-run drift."""
import json, sys

path = sys.argv[1]
d = json.load(open(path, encoding='utf-8-sig'))
circuit = d.get('circuit') or {}
sites = circuit.get('site_measurements') or {}
rows = []
for name, s in sites.items():
    meas = s.get('arms') or {}
    patch = next((a for a in ('swap_all', 'patch', 'noop') if a in meas), None)
    inter = (meas.get(patch) or {}).get('intervention_l2')
    drift = ((s.get('contrasts') or {}).get(list((s.get('contrasts') or {}).keys())[0]) or {}).get('observed_drift_scale_l2') if s.get('contrasts') else None
    if inter is None:
        continue
    rows.append((name, s.get('layer'), s.get('operation'), float(inter), drift))
rows.sort(key=lambda r: -(r[3] / r[4] if r[4] else 0))
print('sites:', len(rows), 'global drift:', circuit.get('baseline_logit_drift_max_abs'))
for r in rows[:12]:
    ratio = (r[3] / r[4]) if r[4] else None
    print('  %-8s L%-3d %-11s intervention=%.4f drift=%s ratio=%s' % (
        r[0], r[1], r[2], r[3], ('%.4f' % r[4]) if r[4] else 'n/a', ('%.3f' % ratio) if ratio else 'n/a'))