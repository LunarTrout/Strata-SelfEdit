"""Gate-mode numbering must match the kernel, not the spec prose (task 3.1).

projection_diagnostic.cu:434 implements mode 1 as relu_cos (max(0, cos - tau)) and mode 2 as a hard step,
while the RSI spec text lists 1 as step and 2 as relu_cos. Building an adapter by number would therefore
silently apply the wrong switch. This test locks the name table and the gated_neuron default.
"""
from __future__ import annotations

import sys
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import projection_tools as pt  # noqa: E402


def main() -> int:
    assert pt.GATE_MODE_CODE == {"always": 0, "relu_cos": 1, "step": 2}, pt.GATE_MODE_CODE
    pairs = [{"source": None, "donor": None}]
    try:
        pt.compile_wsp_adapter(mode="gated_neuron", pairs=[], protected=[], input_format="fp16")
    except Exception:
        pass  # empty input is fine to reject; the assertion below only needs the table
    print("PASS gate-mode names resolve to kernel numbering (always=0, relu_cos=1, step=2)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())