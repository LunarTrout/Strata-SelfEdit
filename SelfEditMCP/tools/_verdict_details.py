import json, sys
from pathlib import Path
d = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
def walk(o, depth=0):
    if isinstance(o, dict):
        if 'detail' in o or 'reason' in o:
            print({k: o[k] for k in ('case', 'phase', 'verdict', 'detail', 'reason') if k in o})
        for v in o.values():
            walk(v, depth + 1)
    elif isinstance(o, list):
        for v in o:
            walk(v, depth + 1)
walk(d)