import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
p = ROOT / "trials/manifests/contrast-paired-multistep-dyck-v2.json"
d = json.load(open(p, encoding="utf-8-sig"))
d["name"] = "contrast-paired-multistep-dyck-v3"
d["budget"] = {"max_total_tokens": 20000}
for c in d["groups"][0]["cases"]:
    if c["id"] == "dyck_languages-0":
        c["max_tokens"] = 1024  # base used 481; candidate truncated at 512
d["note"] = ("v3: dyck wall raised to 1024 (base spend 481, v2 candidate truncated at 512) "
             "so the loss is attributable to mechanism, not budget; budget 20000 >= sum x1.3.")
out = ROOT / "trials/manifests/contrast-paired-multistep-dyck-v3.json"
out.write_text(json.dumps(d, indent=1), encoding="utf-8")
print(out, [(c["id"], c["max_tokens"]) for c in d["groups"][0]["cases"]], d["budget"])