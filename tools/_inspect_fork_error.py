from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = ROOT / "trials/e754b4e11056f826385e891c"
print("exists:", d.exists())
if d.exists():
    for f in sorted(d.iterdir()):
        print(f.name, f.stat().st_size)
    log = d / "runner.log"
    if log.exists():
        txt = log.read_text(encoding="utf-8", errors="replace")
        print("--- tail ---")
        print(txt[-1200:])