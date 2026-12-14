"""Compare per-site intervention l2 against the measured site noise table."""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(p):
    with open(p, "r", encoding="utf-8-sig") as f:
        return json.load(f)

def collect(obj, out):
    if isinstance(obj, dict):
        lay = obj.get("layer")
        for k, v in obj.items():
            if isinstance(v, (int, float)) and ("l2" in k.lower() or "effect" in k.lower() or "noise" in k.lower()):
                key = "%s:%s" % (lay if lay is not None else "?", k)
                out.setdefault(key, []).append(v)
            collect(v, out)
    elif isinstance(obj, list):
        for it in obj:
            collect(it, out)

def main():
    noise = load(os.path.join(ROOT, "trials/evolution/site-noise-table.json"))
    nn = {}
    sh = noise.get("sham_intervention_l2", {})
    for k, v in sh.items():
        if isinstance(v, (int, float)):
            nn[int(k)] = v
    rows = []
    for path in sys.argv[1:]:
        if not os.path.exists(path):
            print("%s: MISSING (run not finished)" % path[-12:])
            continue
        d = load(path)
        found = {}
        collect(d, found)
        for k, vals in sorted(found.items()):
            lay = k.split(":")[0]
            try:
                li = int(lay)
            except Exception:
                continue
            nz = nn.get(li)
            v = max(vals)
            rows.append((path[-12:], k, v, nz, (v / nz) if nz else None))
    print("noise per layer:", json.dumps(nn, sort_keys=True))
    for r in rows:
        ratio = ("%.2f" % r[4]) if isinstance(r[4], float) else "n/a"
        verdict = ("ABOVE_NOISE" if isinstance(r[4], float) and r[4] > 1.0 else
                   ("sub_noise" if isinstance(r[4], float) else "?"))
        print("%s %-14s effect=%.4f noise=%s ratio=%s %s" % (r[0], r[1], r[2], r[3], ratio, verdict))

if __name__ == "__main__":
    main()