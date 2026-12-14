"""Find trials containing contrastable workspace cases with verdicts (win/loss) for checkpoint forks."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
targets = {"transition-a", "transition-b", "retained", "state-step-43", "probe-0", "probe-1"}
for p in ROOT.glob("trials/*/result.json"):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    for pr in r.get("pairs", []):
        if pr.get("case") in targets:
            print(p.parent.name, pr.get("case"), pr.get("verdict"), "driver=", pr.get("params", {}).get("driver") if isinstance(pr.get("params"), dict) else "?")