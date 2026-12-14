"""Audit bench panels for strict-verifier eligibility (research_gate forbids contains/nonempty/regex/numeric)."""
import glob
import json
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BAD = {"contains", "nonempty", "regex", "numeric"}


def cases_of(d):
    if isinstance(d, list):
        return d
    if isinstance(d, dict):
        for k in ("cases", "items", "data"):
            if k in d and isinstance(d[k], list):
                return d[k]
    return []


total = 0
flagged = []
for f in sorted(glob.glob("bench/*.json")):
    try:
        d = json.load(open(f, encoding="utf-8"))
    except Exception as e:
        print(f, "LOAD_ERR", str(e)[:60])
        continue
    cs = cases_of(d)
    total += len(cs)
    for c in cs:
        gids = [g.get("id") for g in c.get("graders", []) if isinstance(g, dict)]
        if any(g in BAD for g in gids):
            flagged.append((f, c.get("case") or c.get("name"), gids))

print("bench files:", len(list(glob.glob('bench/*.json'))), "total cases:", total)
print("cases with forbidden grader:", len(flagged))
for x in flagged[:12]:
    print("  ", x)