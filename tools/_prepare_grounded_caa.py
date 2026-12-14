"""When capture-trial finishes: extract win/loss leg hidden states and prepare grounded CAA inputs."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
tid = sys.argv[1] if len(sys.argv) > 1 else "54d10c9be7b75f051af0d0f3"
r = json.load(open(ROOT / "trials" / tid / "result.json"))
print("status stage:", r.get("summary", {}).get("stage") if isinstance(r.get("summary"), dict) else "?")
for pr in r.get("pairs", []):
    v = str(pr.get("verdict", "")).lower()
    b, c = pr.get("base") or {}, pr.get("candidate") or {}
    print(pr.get("case"), v, "| base keys", list(b.keys())[:8], "| cand keys", list(c.keys())[:8])
    # look for capture/snapshot artifacts referenced in legs
    for side, leg in (("base", b), ("cand", c)):
        for k in leg:
            if "capture" in k or "snapshot" in k or "checkpoints" in k:
                print("  ", side, k, str(leg[k])[:120])