"""Locate a completed diagnostic trial usable as experiment.local_trial."""
import glob, json

rows = []
for f in glob.glob('trials/*/result.json'):
    try:
        d = json.load(open(f, encoding='utf-8-sig'))
    except Exception:
        continue
    s = d.get('summary') or {}
    if not s:
        continue
    cases = sorted({(e or {}).get('case') for e in (d.get('baseline') or []) + (d.get('pairs') or []) if isinstance(e, dict)})
    rows.append((s.get('trial_runtime'), s.get('mode'), s.get('status'), f.replace('\\', '/').split('/')[1], cases[:6]))
rows.sort(key=lambda r: str(r[0]))
print('trials with summary:', len(rows))
for r in rows[-6:]:
    print(r)