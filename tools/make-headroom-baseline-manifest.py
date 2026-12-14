"""Emit a baseline-only multi-case manifest that measures headroom before any pairing.

Why this exists. The recorded rule says a case is usable only when its unedited legs pass often enough, because
without headroom verdicts are meaningless (temporal_sequence-0 passed zero of six and truncated at the ceiling).
This tool copies bench cases verbatim into tagged groups so each repeat gets fresh legs, which a baseline run then
measures without touching the adapter slot.

Usage:  python tools/make-headroom-baseline-manifest.py --case id@bench-file:copies ... --wall 8192 --output NAME.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def parse_spec(spec: str) -> tuple[str, str, int]:
    case_part, rest = spec.split("@", 1)
    file_part, copies_text = rest.split(":", 1)
    return case_part.strip(), file_part.strip(), int(copies_text)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", action="append", required=True, help="id@bench-file:copies, repeatable")
    parser.add_argument("--wall", type=int, default=8192)
    parser.add_argument("--tag-prefix", default="head")
    parser.add_argument("--output", default="headroom-baseline.json")
    options = parser.parse_args()

    groups: list[dict] = []
    sources: list[str] = []
    copies = 0
    for spec in options.case:
        case_id, bench_file, repeats = parse_spec(spec)
        path = ROOT / bench_file if not bench_file.startswith("bench/") else ROOT / bench_file
        data = json.loads(path.read_text(encoding="utf-8"))
        match = [c for c in data["cases"] if c.get("id") == case_id]
        if not match:
            print(f"{case_id} missing from {bench_file}")
            return 1
        original = match[0]
        if bench_file not in sources:
            sources.append(bench_file)
        groups.append({
            "id": f"head-{len(groups)}",
            "defaults": {"driver": {"id": "prompt", "version": "1"}, "graders": [{"id": "contains"}]},
            "cases": [{
                "id": f"{case_id}-copy-{index}",
                "case_key": f"{case_id}-copy-{index}",
                "measurement_tag": f"{options.tag_prefix}-{case_id}-{index}",
                "input": {"prompt": original["input"], "fresh_replay": True},
                "oracle": {"answer": original["target"]},
                "task": original.get("task"),
                "max_tokens": options.wall,
            } for index in range(repeats)],
        })
        copies += repeats

    manifest = {
        "name": options.output.replace(".json", ""),
        "source": ", ".join(sources) + " (BIG-Bench Extra Hard, arXiv 2502.19187v2), verbatim",
        "promotion": "diagnostic",
        "reasoning_effort": "max",
        "budget": {"max_total_tokens": copies * options.wall},
        "groups": groups,
    }
    out = ROOT / "trials" / "manifests" / options.output
    out.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out}: {copies} legs over {len(groups)} cases at ceiling {options.wall}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
