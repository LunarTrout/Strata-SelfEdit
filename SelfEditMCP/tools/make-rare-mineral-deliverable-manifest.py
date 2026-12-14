"""Copy the rare-mineral port and name its artifact as a deliverable, so the HINT lever can fire.

Why this exists. The fresh leg computed the vector (sum 500 printed) and announced success while writing no
solution.txt; the driver's deliverable hint asks for an artefact once it is still missing. Naming it here tests
whether pressure converts knowing into committing on a numerical task. Instruction, oracle and fixtures are
carried unchanged from rare-mineral-portable.json.

Usage:  python tools/make-rare-mineral-deliverable-manifest.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "trials" / "manifests" / "rare-mineral-portable.json"
OUT = ROOT / "trials" / "manifests" / "rare-mineral-deliverable.json"


def main() -> int:
    manifest = json.loads(SRC.read_text(encoding="utf-8"))
    case = manifest["groups"][0]["cases"][0]
    before_files = dict(case["input"]["files"])
    before_task = case["input"]["task"]
    case["input"]["deliverable"] = "solution.txt"
    manifest["name"] = "rare-mineral-deliverable"
    manifest["note"] = ("Same ported task with its artifact named, so the driver's deliverable hint applies. "
                         "Instruction, oracle and fixtures are byte-identical to rare-mineral-portable.json.")
    OUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    check = json.loads(OUT.read_text(encoding="utf-8"))
    kept = check["groups"][0]["cases"][0]
    print(f"wrote {OUT}")
    print(f"  deliverable={kept['input'].get('deliverable')}")
    print(f"  task unchanged={kept['input']['task'] == before_task} ({len(before_task)} chars)")
    print(f"  fixtures unchanged={kept['input']['files'] == before_files} sizes={[len(v) for v in before_files.values()]}")
    print(f"  oracle unchanged={kept['oracle'] == case['oracle']} fresh at case level={kept.get('fresh_replay')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
