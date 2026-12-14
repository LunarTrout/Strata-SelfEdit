import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
proj = ROOT / "trials/projection"
dirs = sorted(proj.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)[:8]
for d in dirs:
    out = d / "output"
    files = sorted(f.name for f in out.iterdir()) if out.exists() else []
    print(d.name, d.stat().st_size, files[:8])