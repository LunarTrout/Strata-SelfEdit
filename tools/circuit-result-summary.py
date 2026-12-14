"""Summarise a circuit diagnostic result: which sites captured and how arms differed.

Usage:  python tools/circuit-result-summary.py RUN_ID
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    run = sys.argv[1] if len(sys.argv) > 1 else "7b8622e6d6cf44eba86f544c69fd6e06"
    path = ROOT / "trials" / "projection" / run / "output" / "result.json"
    if not path.exists():
        print(f"no result yet at {path}")
        return 1
    data = json.loads(path.read_text(encoding="utf-8"))
    circuit = data.get("circuit") or {}
    for target in circuit.get("targets", []) or []:
        print(f"target {target}")
    for comparison in data.get("logits_compare", []) or []:
        print(f"compare {comparison.get('vs'):<12} max delta {comparison.get('max_abs_delta'):.4f} "
              f"changed {comparison.get('changed_values')} equal {comparison.get('bitwise_equal')}")
    for case in data.get("cases", []) or []:
        print(f"arm {case.get('case'):<12} tokens {case.get('tokens')} selfedit {case.get('selfedit')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
