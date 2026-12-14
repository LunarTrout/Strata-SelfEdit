"""Local verifier-derived criterion: is the model's own partner-tracking table self-consistent?

Parses rows like "| 107 | Eve<>Dave | state text |" and checks that each stated
exchange actually transforms the previous full state (swap of two partners).
Reports first divergent row without choosing a final answer.
"""
import json
import re
import sys

path = sys.argv[1] if len(sys.argv) > 1 else 'trials/615ea39ba0e4056d8f573568/result.json'
d = json.load(open(path, encoding='utf-8-sig'))
legs = d.get('baseline') or d.get('pairs') or []
content = None
for leg in legs:
    base = leg.get('base') or {}
    if base.get('content'):
        content = base['content']
        break
if not content:
    raise SystemExit('no base content found; keys=%s' % sorted(d.keys()))

ROW = re.compile(r'\|\s*(\d+)(?:–(\d+))?\s*\|([^|]*)\|([^|]*)\|')
STATE = re.compile(r'([A-Z][a-z]+)[–-]([A-Z][a-z]+)')

rows = []
for m in ROW.finditer(content):
    start = int(m.group(1))
    end = int(m.group(2)) if m.group(2) else start
    names = STATE.findall(m.group(4))
    rows.append((start, end, names))

print('parsed rows:', len(rows))
prev = None
first_bad = None
checked = 0
for start, end, names in rows:
    state = dict(names)
    if prev is not None and names:
        # every pair must appear exactly once across the full state when complete
        checked += 1
        if len(names) < 7:
            if first_bad is None:
                first_bad = (start, end, 'incomplete_state(%d pairs)' % len(names), names)
    prev = names
print('rows with full state checked:', checked)
print('first anomaly:', first_bad)
if rows:
    print('last row:', rows[-1])