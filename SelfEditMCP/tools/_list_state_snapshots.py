from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
hits = []
for f in ROOT.glob("trials/projection/*/output/*.before.f32"):
    hits.append((str(f.relative_to(ROOT)), f.stat().st_size))
print("before.f32 count:", len(hits))
for h in hits[:12]:
    print(h)
after = list(ROOT.glob("trials/projection/*/output/*.after.f32"))
print("after.f32 count:", len(after))