import json, os, sys

IDS = """54d10c9be7b75f051af0d0f3 c042d81b521420dcdc9f4ebb c295d0a0fb9ef71b0b414cc0
2fa10f6f7900d26ba076aa87 e4f59a63f18335eddee337cd 7eb48b8c7eb82719020c49a4
48f0d908a082aeb9f2e637c0 752fc981f797ddebf4652f1e 5dd6f165db00cea3a3eb92d9
b16860d423cb80ed4f5201ba 4782fd7aba2d4981ad795bb6 9f5e8daa2f5a0c70d0472875
c56a394f03207e0888295810 fe6fc9b49e3dd315fc9940f4 2955fa5fc0d6b9df5d2f74a7
fb24a914ecba224f2e86a38b 0516dcb85c01929bf3db2a25 ff1c1ea13dce8216681a2c9f
30499b3e30899dc63e51cba6 16e98434fcb30ef53339eae1 ad0dde8c97df40e3408f9de6""".split()

BASE = r"C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\trials"
rows = []
for tid in IDS:
    p = os.path.join(BASE, tid, "result.json")
    if not os.path.exists(p):
        rows.append((tid, "MISSING", "", "", "", "", ""))
        continue
    try:
        d = json.load(open(p, encoding="utf-8-sig"))
    except Exception as e:
        rows.append((tid, "PARSE_ERR", str(e)[:60], "", "", "", ""))
        continue
    s = d.get("summary") or {}
    cases = d.get("cases") or []
    # per-case verdicts
    verds = {}
    for c in cases:
        verds.setdefault(c.get("phase"), []).append((c.get("case"), c.get("verdict")))
    rows.append((tid,
                 d.get("status"),
                 str(d.get("adapter_id")),
                 str(s.get("wins")), str(s.get("losses")),
                 str(s.get("both_failed")), str(s.get("passed")),
                 json.dumps(verds, ensure_ascii=False)[:200]))

for r in rows:
    print(" | ".join(str(x) for x in r))
print()
print("counts:")
from collections import Counter
print(Counter(r[1] for r in rows))