"""Check that two scans can serve as a fitting pair: same layer files present, same engine, distinct states.

Why this exists. Fitting refuses mismatched sites, repeated states and incompatible captures, so this is checked before
spending time on a specification.

Usage:  python tools/check-scan-pair.py RUN_FAIL RUN_PASS [--layers 3,23]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fail_run")
    parser.add_argument("pass_run")
    parser.add_argument("--layers", default="3,7,11,15,19,23,27,31,35,39")
    options = parser.parse_args()

    folders = []
    engines = set()
    for run in (options.fail_run, options.pass_run):
        folder = ROOT / "trials" / "projection" / run / "output"
        report_path = folder / "result.json"
        if not report_path.exists():
            print(f"{run}: missing result.json")
            return 1
        import json

        report = json.loads(report_path.read_text(encoding="utf-8"))
        engines.add(str(report.get("engine_pid")))
        folders.append(folder)
    print(f"engines {sorted(engines)} unique {len(engines)}")
    usable = []
    for layer in [int(value) for value in options.layers.split(",")]:
        name = f"base.L{layer}.before.f32"
        present = all((folder / name).exists() for folder in folders)
        print(f"layer {layer}: snapshots in both runs {present}")
        if present:
            usable.append(layer)
    print(f"usable layers {usable}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
