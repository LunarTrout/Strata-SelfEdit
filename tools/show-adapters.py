"""Print the shape of the session's rank-1 adapters side by side.

Used to answer, from the artifacts rather than from memory, whether the leader's direction
was finger-picked or measured and how the three candidates differ.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ADAPTERS = sys.argv[1:] or [
    "1121f762396e8a28460b0e58",   # leader, layer 23, finger-picked
    "91a9e8577bf42df7a27b4673",   # CAA on layer 23, measured
    "da7f87bd09e212e3a7aaee46",   # CAA on layer 15, measured
    "9a0fbe97deae85b00f7717f8",   # promoted on a held-out win that did not reproduce
    "e63138940de2f1244f5a5bf1",   # three-component library, closed as not-a-promotion
]

for adapter_id in ADAPTERS:
    path = ROOT / "adapters" / (adapter_id + ".json")
    if not path.is_file():
        print(f"=== {adapter_id} MISSING ===")
        continue
    data = json.loads(path.read_text(encoding="utf-8"))
    print(f"=== {adapter_id} ===")
    for key in ("format", "tensor", "layer", "alpha", "output_dim", "parent", "model"):
        if key in data:
            print(f"  {key:<12} {data[key]}")
    direction = data.get("unit_direction")
    if direction is not None:
        # unit_direction is not always a flat vector: some adapters store it as a list of
        # [index, value] pairs or as nested lists.  Flatten whatever shape it has.
        flat = []
        for item in direction:
            if isinstance(item, (list, tuple)):
                flat.extend(float(part) for part in item)
            else:
                flat.append(float(item))
        nonzero = [(i, round(value, 4)) for i, value in enumerate(flat) if abs(value) > 1e-9]
        print(f"  direction    len={len(flat)} nonzero={len(nonzero)} {nonzero[:8]}")
    for component in data.get("components") or []:
        print("  component    tensor=%s layer=%s rank=%s scale=%s"
              % (component.get("tensor"), component.get("layer"),
                 component.get("rank"), component.get("scale")))
    hypothesis = (data.get("hypothesis") or "").split("\n")[0]
    print(f"  hypothesis   {hypothesis[:160]}")
    print()