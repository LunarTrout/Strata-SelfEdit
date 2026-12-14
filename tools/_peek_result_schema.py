import json, os
p = r"C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\trials\ad0dde8c97df40e3408f9de6\result.json"
d = json.load(open(p, encoding="utf-8-sig"))
print("TOP KEYS:", list(d.keys()))
for k, v in d.items():
    if isinstance(v, dict):
        print(f"  {k}: dict keys={list(v.keys())[:20]}")
    elif isinstance(v, list):
        print(f"  {k}: list len={len(v)} first={str(v[0])[:120] if v else None}")
    else:
        print(f"  {k}: {str(v)[:100]}")