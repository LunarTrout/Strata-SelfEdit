import json, sys
r = json.load(open(sys.argv[1]))
for p in r["pairs"]:
    def last(c):
        t = (c.get("content") or "").strip().splitlines()
        return t[-1][:60] if t else ""
    print(p["case"], "| base:", last(p["base"]), "| cand:", last(p["candidate"]))