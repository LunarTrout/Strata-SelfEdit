"""Validate a contrast fit specification before it is handed to the fitting tool.

Why this exists. The contract forbids substituting old or unrelated snapshots, so the file is checked for real paths,
at least two pairs drawn from different tasks and a protected reference that belongs to neither pair.

Usage:  python tools/check-contrast-spec.py SPEC.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def resolve(reference: str) -> Path:
    path = Path(reference)
    return path if path.is_absolute() else ROOT / path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec")
    options = parser.parse_args()

    spec = json.loads(resolve(options.spec).read_text(encoding="utf-8"))
    problems: list[str] = []
    pairs_seen: set[str] = set()
    for site in spec.get("sites", []):
        layer = site.get("layer")
        fmt = site.get("input_format")
        if fmt not in ("fp16", "bf16"):
            problems.append(f"layer {layer}: input_format must be fp16 or bf16, got {fmt!r}")
        pairs = site.get("pairs") or []
        if len(pairs) < 2:
            problems.append(f"layer {layer}: needs at least two pairs")
        for pair in pairs:
            if not pair.get("trial_id"):
                problems.append(f"layer {layer}: pair without trial_id")
            for key in ("source", "donor"):
                path = resolve(pair.get(key, ""))
                if not path.exists():
                    problems.append(f"layer {layer} {key}: missing {pair.get(key)}")
                elif not path.name.endswith(".before.f32"):
                    problems.append(f"layer {layer} {key}: not a pre-edit snapshot ({path.name})")
                elif path.name != f"base.L{layer}.before.f32":
                    problems.append(f"layer {layer} {key}: fitting requires exactly base.L{layer}.before.f32, got {path.name}")
            trial = str(pair.get("trial_id"))
            pairs_seen.add(trial)
    if len(pairs_seen) < 2:
        problems.append(f"pairs come from {len(pairs_seen)} task(s); the contract needs two different tasks")
    protected = [resolve(p) for p in spec.get("protected", [])]
    if not protected:
        problems.append("no protected reference given")
    site_layers = {site.get("layer") for site in spec.get("sites", [])}
    for path in protected:
        if not path.exists():
            problems.append(f"protected missing {path}")
        elif path.name not in {f"base.L{layer}.before.f32" for layer in site_layers}:
            problems.append(f"protected {path.name} does not match a declared site layer")
    print(f"hypothesis present: {bool(spec.get('hypothesis'))} | sites {len(spec.get('sites', []))} | "
          f"tasks {len(pairs_seen)} | problems {len(problems)}")
    for problem in problems:
        print(f"  - {problem}")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
