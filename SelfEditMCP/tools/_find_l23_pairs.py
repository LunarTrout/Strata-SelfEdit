from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
runs = []
for d in sorted(ROOT.glob("trials/projection/*/output")):
    names = {f.name for f in d.iterdir()}
    has_base = any(n.startswith("base.L23.") for n in names)
    has_patch = any(("patch" in n or "01-" in n) and "L23" in n for n in names)
    if has_base and has_patch:
        runs.append((str(d.relative_to(ROOT)), sorted(names)[:8]))
print("runs with base+patch L23:", len(runs))
for r in runs[:6]:
    print(r)