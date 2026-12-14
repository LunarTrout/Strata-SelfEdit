"""Offline regrade of the format-lever run: boxed-content equality against the unchanged target."""
import json, glob, re, sys, unicodedata

trial = sys.argv[1] if len(sys.argv) > 1 else '9225976eb12c56a247ab52a7'
from pathlib import Path
state_path = Path("trials") / trial / "state.json"
if state_path.exists():
    status = json.loads(state_path.read_text(encoding="utf-8"))["status"]
    if status not in {"baseline", "passed", "failed"}:
        raise SystemExit(f"{trial}: {status}; incomplete trials cannot be scored.")
suites = {}
for f in glob.glob('bench/*.json'):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('target') is not None:
            suites.setdefault(c['id'], str(c['target']))

n = lambda s: re.sub(r'[^a-z0-9]+', '', unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode())
d = json.load(open(f'trials/{trial}/result.json', encoding='utf-8'))
legs = d.get('pairs') or d.get('baseline') or []
hits = 0
for e in legs:
    gold = suites.get(e['case'].replace('-plain', '').replace('-cue', ''), '')
    content = (e.get('base') or {}).get('content') or ''
    boxed = [n(x) for x in re.findall(r'boxed\{([^}]*)\}', content)]
    ok = bool(gold) and n(gold) in boxed
    hits += int(ok)
    print(e['case'], 'gold=', repr(gold)[:24], 'boxed_ok=', ok)
print(f'FORMAT LEVER extracted pass: {hits}/{len(legs)}')