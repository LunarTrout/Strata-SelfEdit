"""Offline pre-gate over archived proposals: predicted logit shift vs measured noise band.

Calibration used (measured earlier): sensitivity 0.6268 logits per unit of state-norm shift, and the
same-run control noise band is 0.7-1.25 (lesson 200). A proposal whose predicted shift stays inside
the band cannot be interpreted, so it is rejected without spending the exclusive engine lease.
"""
import json, glob, math

SENS = 0.6268
BAND = (0.7, 1.25)
rows = []
for f in glob.glob('trials/evolution/*.proposal.json'):
    d = json.loads(open(f, encoding='utf-8-sig').read())
    lefts, rights = d.get('lefts'), d.get('rights')
    if not lefts or not rights:
        continue
    nl = math.sqrt(sum(x * x for x in lefts[0]))
    nr = math.sqrt(sum(x * x for x in rights[0]))
    mag = nl * nr
    rows.append((round(SENS * mag, 4), round(nl, 4), round(nr, 4), f.split('\\')[-1][:12], d.get('rank')))
rows.sort(reverse=True)
print('total', len(rows), 'band', BAND)
for r in rows[:8]:
    print(r)
above = [r for r in rows if r[0] > BAND[1]]
print('above_band', len(above))