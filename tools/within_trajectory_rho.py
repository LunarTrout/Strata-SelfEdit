"""Coherence of deltas inside ONE trajectory: consecutive positions of the same prompt.

Lesson 360 showed cross-case identical-prefix pairs give rho ~0.25 and kappa 0.0014 (needs ~5500 pairs).
This measures the alternative the spec asks for: a causal step isolated inside a single trajectory, where
the delta is not mixed across cases. Rows are captured at increasing positions of one real prompt and the
consecutive differences are compared pairwise.
"""
from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import projection_tools as pt  # noqa: E402
from tools.mk_tokens import load_tokenizer  # noqa: E402

ADAPTER = "3c2937a7e9b5bf87cf950e61"
SERVER = "http://127.0.0.1:8083"


def capture(ids, position, layer):
    parent = ROOT / "trials" / "projection" / uuid.uuid4().hex
    parent.mkdir(parents=True)
    (parent / "prompt.tokens").write_text(",".join(map(str, ids)), encoding="ascii")
    out = parent / "output"
    cmd = [sys.executable, str(ROOT / "probe-paired.py"), ADAPTER, str(parent / "prompt.tokens"),
           "--hot-server", SERVER, "--cases", "base", "--max-new", "1",
           "--projection-layer", str(layer), "--projection-position", str(position),
           "--projection-operation", "qsa_output", "--out", str(out)]
    done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    row = out / "00-base.before.f32"
    return str(row) if row.is_file() else None


def main():
    layer = int(os.environ.get("WT_LAYER", "39"))
    count = int(os.environ.get("WT_COUNT", "12"))
    step = int(os.environ.get("WT_STEP", "25"))
    start = int(os.environ.get("WT_START", "60"))
    case_id = os.environ.get("WT_CASE", "shuffled_objects-0")
    suite = os.environ.get("WT_SUITE", "bbeh23.json")
    bench = json.loads((ROOT / "bench" / suite).read_text(encoding="utf-8-sig"))
    entry = {c["id"]: c for c in bench["cases"]}[case_id]
    prompt = entry["input"] if isinstance(entry.get("input"), str) else entry["input"]["prompt"]
    tok = load_tokenizer()
    ids = tok.encode(prompt)[:400]
    rows = []
    for i in range(count):
        pos = start + i * step
        if pos >= len(ids) - 1:
            break
        row = capture(ids, pos, layer)
        if row:
            rows.append({"position": pos, "row": row})
    deltas = []
    for a, b in zip(rows, rows[1:]):
        _, ya = pt.snapshot(a["row"], "fp16")
        _, yb = pt.snapshot(b["row"], "fp16")
        d = np.asarray(yb, dtype=np.float64) - np.asarray(ya, dtype=np.float64)
        n = float(np.linalg.norm(d))
        if n > 0:
            deltas.append(d / n)
    rho = None
    if len(deltas) >= 2:
        mat = np.stack(deltas)
        gram = mat @ mat.T
        off = gram[~np.eye(len(deltas), dtype=bool)]
        rho = float(off.mean())
    result = {"case": case_id, "layer": layer, "rows": len(rows), "deltas": len(deltas),
              "rho_within_trajectory": rho}
    print(json.dumps(result))
    (ROOT / "trials" / "logic-fork" / f"within-trajectory-{case_id}-l{layer}.json").write_text(
        json.dumps(result, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()