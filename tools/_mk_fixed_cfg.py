"""Build the deterministic 'fixed' lease config: same Swift 512K profile, fixed sampling and no
adaptive expert split / prompt lookup / spec decoding / expert-profile mutation."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = ROOT / "lease-server" / "config-swift-l23-p8083.json"
cfg = json.loads(src.read_text(encoding="utf-8-sig"))
cfg["port"] = 8093
cfg["log"] = cfg["log"].replace("lease-swift-l23-8083", "lease-fixed-swift-l23-8093")
cfg["env"]["STRATA_PREFILL_CPU_SHARE"] = "0"
cfg["sampling"] = {"temperature": 0.0, "top_p": 1.0, "top_k": 1, "min_p": 0.0,
                   "presence_penalty": 0.0, "repetition_penalty": 1.0, "penalty_last_n": 0}

DROP_WITH_VALUE = {"--lookup-max-t", "--spec", "--spec-min-p", "--expert-profile-save-every"}
args, skip = cfg["args"], False
clean = []
for i, value in enumerate(args):
    if skip:
        skip = False
        continue
    if value in DROP_WITH_VALUE:
        nxt = args[i + 1] if i + 1 < len(args) else None
        skip = nxt is not None and not nxt.startswith("--")
        continue
    clean.append(value)
cfg["args"] = clean
out = ROOT / "lease-server" / "config-fixed-swift-l23-p8093.json"
out.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
print("port", cfg["port"], "| args", len(clean), "->", len(args))
print("lookup kept:", any("lookup" in a for a in clean), "| spec kept:", any(a == "--spec" for a in clean),
      "| profile-save-every kept:", any("save-every" in a for a in clean))