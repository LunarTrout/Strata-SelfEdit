"""Write a contrast fit specification over the two ready trials on this runtime.

Why this exists. The fitting step needs pair references plus protected rows at one site.

Usage:  python tools/mk-contrast-fit-spec.py [layer]
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITES = [
    dict(trial_id="bc21df655b32de2e4d3714fd", run="c95554c9070b41ea82ef5d1400634faf"),
    dict(trial_id="4f774826c90ce8c05ac017c1", run="dd434f6fbda440b088371c84d4d8f95f"),
]


def main() -> int:
    layer = int(sys.argv[1]) if len(sys.argv) > 1 else 15
    spec = {
        "hypothesis": "Output projection change fitted from matched failure and success states of two independent examples.",
        "sites": [dict(layer=layer, input_format="f32", rank=1,
                       pairs=[dict(trial_id=item["trial_id"], source="x", donor="y") for item in SITES],
                       protected=[])],
    }
    out = ROOT / "trials" / "manifests" / f"contrast-fit-spec-l{layer}.json"
    out.write_text(__import__("json").dumps(spec, indent=1), encoding="utf-8")
    print(out.relative_to(ROOT).as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main())
