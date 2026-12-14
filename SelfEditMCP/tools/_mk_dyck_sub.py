from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
t = [int(x) for x in (ROOT / "trials/tokens/dyck_languages-0-gap.tokens").read_text().replace(",", " ").split()]
sub = t[:1000]
out = ROOT / "trials/tokens/dyck-sub1000.tokens"
out.write_text(",".join(map(str, sub)), encoding="utf-8")
print(out, len(sub), sub[-6:])