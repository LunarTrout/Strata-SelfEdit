"""Extract generation token sequences from a trajectory events.jsonl for grounded CAA contrasts."""
import json, sys
from pathlib import Path

path = sys.argv[1]
lines = Path(path).read_text(encoding='utf-8').splitlines()
print('n lines', len(lines))
for i, ln in enumerate(lines[:6]):
    try:
        d = json.loads(ln)
    except Exception:
        print(i, 'unparsed', ln[:80])
        continue
    print(i, 'keys', list(d.keys())[:8], 'type', d.get('type'))