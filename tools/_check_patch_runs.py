from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = ROOT / "trials/projection/399d5b2f8f904d20bcbebd053505dd97"
print("exists:", d.exists())
if d.exists():
    for f in sorted(d.rglob("*")):
        print(f.relative_to(ROOT), f.stat().st_size)
# also find any run with both base and patch L23 states
hits = []
for run in ROOT.glob("trials/projection/*/output"):
    names = [f.name for f in run.iterdir()] if run.exists() else []
    if any(n.endswith(".before.f32") for n in names) and len(names) >= 3:
        hits.append((run.parent.name, names[:6]))
print("multi-snapshot runs:", len(hits))
for h in hits[:5]:
    print(h)