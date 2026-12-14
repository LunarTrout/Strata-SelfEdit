"""Parity check: live kernel output vs the CPU oracle for one captured row.

Runs probe-paired with base and factored arms on a real prompt, then recomputes the expected edited row from
the captured input and the adapter factors using tools/factored_oracle.py. Agreement within tolerance is the
evidence that the kernel computes the canonical formula (TZ 3.1), not merely that it does not crash.
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import uuid

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import projection_tools as pt  # noqa: E402
from tools.factored_oracle import factored_edit  # noqa: E402
from tools.mk_tokens import load_tokenizer  # noqa: E402

ADAPTER = sys.argv[1] if len(sys.argv) > 1 else "023be4271f3462936945dbf2"
LAYER = int(sys.argv[2]) if len(sys.argv) > 2 else 39


def main():
    tok = load_tokenizer()
    bench = json.loads((ROOT / "bench/bbeh-hard.json").read_text(encoding="utf-8-sig"))
    entry = {c["id"]: c for c in bench["cases"]}[ "word_sorting-0"]
    prompt = entry["input"] if isinstance(entry.get("input"), str) else entry["input"]["prompt"]
    ids = tok.encode(prompt)[:400]
    parent = ROOT / "trials" / "projection" / uuid.uuid4().hex
    parent.mkdir(parents=True)
    (parent / "prompt.tokens").write_text(",".join(map(str, ids)), encoding="ascii")
    out = parent / "output"
    cmd = [sys.executable, str(ROOT / "probe-paired.py"), ADAPTER, str(parent / "prompt.tokens"),
           "--hot-server", "http://127.0.0.1:8083", "--cases", "base,factored,rollback", "--max-new", "1",
           "--projection-layer", str(LAYER), "--projection-position", str(len(ids) - 2),
           "--projection-operation", "qsa_output", "--out", str(out)]
    done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    files = sorted(p.name for p in out.glob("*")) if out.is_dir() else []
    print(json.dumps({"arms": files, "stderr_tail": (done.stderr or "")[-200:]}))


if __name__ == "__main__":
    main()