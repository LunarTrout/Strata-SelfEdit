"""Pack the gated L39 candidate with the current server code, outside the resident MCP process.

The resident MCP was loaded before lessons 345-350 landed, so its pack_factored_adapter drops the inline
gate detector. Importing the module fresh in this process exercises the fixed code path and writes a real
artifact that the lease can apply, without restarting anything.
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import server  # noqa: E402

proposal = "trials/projection/gated-l39-v2.proposal.json"
result = server.pack_factored_adapter(
    entries=[{"proposal": proposal, "scale": 1}],
    hypothesis="Gated (relu_cos, preserve_norm) L39 edit on the measured gold-wrong pair with a protected "
               "passing state; verifies P1 conditional mechanics packed by the fixed code path.",
)
adapter_id = result["adapter_id"]
artifact = json.loads((ROOT / "adapters" / f"{adapter_id}.json").read_text(encoding="utf-8-sig"))
component = artifact["components"][0]
print(json.dumps({"adapter_id": adapter_id,
                  "gate_mode": component.get("gate_mode"),
                  "preserve_norm": component.get("preserve_norm"),
                  "thresholds": component.get("thresholds"),
                  "has_gate": bool(component.get("gate_sha256")),
                  "model": artifact.get("model")}, indent=1))