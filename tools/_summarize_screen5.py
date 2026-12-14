import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = json.load(open(ROOT / "trials/evolution/dyck-finalization-screen5.json", encoding="utf-8"))
for arm in ("real", "random"):
    runs = d[arm]
    for k in ("11", "no"):
        vals = [r.get(k) for r in runs if r.get(k) is not None]
        mean = sum(vals) / len(vals) if vals else float("nan")
        stable = all(v > 0 for v in vals) or all(v < 0 for v in vals)
        print(arm, k, "n", len(vals), "mean", round(mean, 3), "stable_sign", stable, "vals", [round(v, 2) for v in vals])