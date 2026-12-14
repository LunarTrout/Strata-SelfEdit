"""Create a new adapter record with a different alpha, reusing an existing direction verbatim.

Why this exists. Dose-response questions need the same direction at another magnitude, so the direction must not be
regenerated; copying it keeps geometry identical and the identifier reproducible because records hash their content.

Usage:  python tools/make-dose-adapter.py SOURCE_ADAPTER.json --alpha 8 --output NAME.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def encode(obj: object) -> str:
    return json.dumps(obj, ensure_ascii=True, allow_nan=False, sort_keys=True, separators=(",", ":"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("--alpha", type=float, required=True)
    parser.add_argument("--output", default="dose-adapter.json")
    parser.add_argument("--hypothesis", default="Same direction at a different magnitude for dose comparison.")
    options = parser.parse_args()

    source = json.loads((ROOT / "adapters" / options.source).read_text(encoding="utf-8"))
    payload = dict(source)
    payload["alpha"] = float(options.alpha)
    payload["hypothesis"] = options.hypothesis
    payload.pop("parent", None)

    key = hashlib.sha256(encode(payload).encode()).hexdigest()[:24]
    out = ROOT / "adapters" / f"{key}.json"
    if out.exists():
        print(f"exists already: {out.name}")
        return 0
    temp = out.with_suffix("." + key + ".tmp")
    temp.write_text(encode(payload) + "\n", encoding="utf-8")
    temp.replace(out)
    print(f"wrote {out.name} alpha {options.alpha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
