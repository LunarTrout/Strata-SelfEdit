"""Check that candidate legs in paired runs actually carried the adapter and base legs ran without it.

Why this exists. Attributing losses to an edit requires proof the edit was applied on those very legs.

Usage:  python tools/verify-adapter-application.py TRIAL_ID=LABEL [TRIAL_ID=LABEL ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    specs = sys.argv[1:] or ["09debfb5a12ce7979344badd=b1"]
    for spec in specs:
        trial_id, _, label = spec.partition("=")
        path = ROOT / "trials" / trial_id / "pairs.partial.json"
        if not path.is_file():
            print(f"{label}: missing")
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        pairs = data.get("pairs") or []
        cand_ok = base_off = 0
        for pair in pairs:
            case_id = str(pair.get("case", ""))
            # adapter_proof lives in the per-leg files, not inside the nested pair legs.
            for side, want in (("candidate", True), ("base", False)):
                leg_path = ROOT / "trials" / trial_id / f"{case_id}.{side}.json"
                if not leg_path.is_file():
                    continue
                leg = json.loads(leg_path.read_text(encoding="utf-8"))
                proof = leg.get("adapter_proof") or []
                applied = bool(proof) and all(x != "off" for x in proof)
                if applied == want:
                    if want:
                        cand_ok += 1
                    else:
                        base_off += 1
        print(f"{label}: {len(pairs)} pairs | candidate proof {cand_ok} | base off {base_off}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
