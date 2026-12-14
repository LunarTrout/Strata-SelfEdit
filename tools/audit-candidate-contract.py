"""Check that contrast candidates satisfy the executable contract before any of them is promoted.

Why this exists. Promotion must not rest on a rank outside the allowed range, a scale beyond localized substitution or
a tensor the engine cannot edit; each candidate is verified against its own file.

Usage:  python tools/audit-candidate-contract.py IDS... [--live-ids FILE]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_RANK = 4


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="+")
    options = parser.parse_args()

    problems = 0
    for adapter_id in options.ids:
        path = ROOT / "adapters" / f"{adapter_id}.json"
        if not path.exists():
            print(f"{adapter_id}: missing")
            problems += 1
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        entries = data.get("entries") or data.get("components") or []
        for entry in entries:
            rank = int(entry.get("rank") or 0)
            scale = float(entry.get("scale", 1.0))
            tensor = str(entry.get("tensor") or "")
            notes = []
            if rank < 1 or rank > MAX_RANK:
                notes.append(f"rank {rank} outside 1..{MAX_RANK}")
            if abs(1.0 - scale) > 1.0:
                notes.append(f"scale {scale} outside localized range")
            layer = tensor.split(".")[1] if tensor.count(".") >= 2 else "?"
            recurrent = ".ssm_out." in tensor
            # full_attention_interval = 4 puts the QSA slots at layer % 4 == 3 only; multiples of 4 are GDN.
            attention_slot = layer.isdigit() and int(layer) % 4 == 3
            if not recurrent and not attention_slot:
                notes.append("layer is neither a recurrent output nor an attention slot")
            print(f"{adapter_id} {tensor} rank {rank} scale {scale} {'OK' if not notes else '; '.join(notes)}")
            problems += len(notes)
    print(f"problems {problems}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
