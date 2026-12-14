"""Print verbatim bench prompts as a JSON array for activation probing, split by measured reliability.

Why this exists. Probing must use real benchmark text rather than invented strings, and cases whose unedited legs
fail too often cannot define either group; the script therefore reads the reliability table from a file of ids and
prints only the selected prompts, preserving provenance and measurability.

Usage:  python tools/emit-caa-prompts.py --case id@bench-file --group positive|negative ...
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", action="append", required=True, help="id@bench-file, repeatable")
    options = parser.parse_args()

    prompts: list[str] = []
    for spec in options.case:
        case_id, bench_file = spec.split("@", 1)
        data = json.loads((ROOT / bench_file).read_text(encoding="utf-8"))
        match = [c for c in data["cases"] if c.get("id") == case_id]
        if not match:
            print(f"{case_id} missing from {bench_file}")
            return 1
        prompts.append(match[0]["input"])
    out = ROOT / "trials" / "caa-prompts.json"
    out.write_text(json.dumps(prompts, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out}: {len(prompts)} verbatim prompts, lengths {[len(p) for p in prompts]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
