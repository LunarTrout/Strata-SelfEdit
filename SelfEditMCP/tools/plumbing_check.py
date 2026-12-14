"""Plumbing check: probe -> make_direction -> apply.  Cheap (prefill probes + one tiny generation).

Answers the only question that matters before any measurement: does the live engine actually return
prefill means for our exact prompts, does it build an adapter from them, and does it then honour
`X-Strata-Adapter` on a generation?  Prints a compact fingerprint of each artifact.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import server  # noqa: E402
sys.path.insert(0, str(ROOT / "tools"))
from build_caa import case_prompt  # noqa: E402

SOLVED = ["dyck_languages-0", "disambiguation_qa-0"]
FAILED = ["causal_understanding-0", "buggy_tables-0"]

suite = json.loads((server.BENCH_ROOT / "bbeh23.json").read_text(encoding="utf-8"))
by_id = {case["id"]: case for case in suite["cases"]}

pos = server.probe_activations([case_prompt(by_id[c]) for c in SOLVED], "plumb-solved")
neg = server.probe_activations([case_prompt(by_id[c]) for c in FAILED], "plumb-failed")
print("[probe] keys", sorted(pos)[:8])
print("[probe] tensor", pos.get("tensor"), "shape", pos.get("shape"), "mean_norm",
      round(float(pos.get("mean_norm") or 0), 3) if isinstance(pos.get("mean_norm"), (int, float)) else pos.get("mean_norm"))
print("[probe] neg tensor", neg.get("tensor"), "shape", neg.get("shape"))

out = server.make_direction(pos["activation_ids"], neg["activation_ids"], alpha=-1.0,
                            hypothesis="plumbing: solved-prefill minus failed-prefill, alpha -1")
print("[adapter]", json.dumps({k: out[k] for k in out if k in ("adapter_id", "difference_norm", "alpha", "tensor")}))

res = server._bench_chat("Reply with the single word OK and nothing else.", str(out["adapter_id"]), 12,
                         timeout=300, effort="off")
print("[apply] applied=", res.get("applied"), " error=", res.get("error"), " content=", repr((res.get("content") or "")[:40]))
print("[verdict] adapter_applied =", str(res.get("applied")).strip() == str(out["adapter_id"]).strip())
