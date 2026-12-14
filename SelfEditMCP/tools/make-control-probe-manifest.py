"""Build a package listing several benchmark questions so a passing reference can be identified by measurement.

Why this exists. Reference cases keep flipping between runs, so the choice rests on recorded verdicts instead of hope.

Usage:  python tools/make-control-probe-manifest.py --fork bbeh-hard.json:word_sorting-0 --controls bbeh23.json:a,b,c --out probe.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name: str) -> list[dict]:
    file_name = name if name.endswith(".json") else f"{name}.json"
    for folder in ("trials/manifests", "bench"):
        path = ROOT / folder / file_name
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else (data.get("cases") or [c for g in data["groups"] for c in g["cases"]])
    raise SystemExit(f"missing {file_name}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fork", required=True)
    parser.add_argument("--controls", required=True)
    parser.add_argument("--out", required=True)
    options = parser.parse_args()

    fork_name, fork_id = options.fork.split(":")
    control_file, control_ids = options.controls.split(":")
    source = {case["id"]: case for case in load(control_file)}
    fork_source = {case["id"]: case for case in load(fork_name)}

    rows = []
    for row_source in [fork_source[fork_id]] + [source[name] for name in control_ids.split(",") if name.strip()]:
        row = dict(row_source)
        row.setdefault("max_tokens", 8192)
        if "target" in row and "oracle" not in row:
            row["oracle"] = {"answer": row.pop("target")}
        if isinstance(row.get("input"), str):
            row["input"] = {"prompt": row["input"], "fresh_replay": True}
        if not row.get("graders"):
            keys = set(row.get("oracle") or {})
            if "target" in keys and "answer" not in keys:
                row.setdefault("oracle", {})["answer"] = row["oracle"].pop("target")
                keys = set(row["oracle"])
            if keys == {"answer"}:
                row["graders"] = [{"id": "exact_answer"}]
            elif "tests_code" in keys:
                row["graders"] = [{"id": "workspace_tests"}] if row.get("task") else [{"id": "python_tests"}]
        rows.append(row)
    for index, row in enumerate(rows):
        row["regression"] = False
        row["held_out"] = False

    bundle = {"name": options.out.replace(".json", ""), "promotion": "diagnostic", "reasoning_effort": "max",
              "budget": {"max_total_tokens": sum(2 * (row.get("max_tokens") or 8192) for row in rows)},
              "groups": [{"id": "probe", "defaults": {"driver": {"id": "prompt", "version": "1"}}, "cases": rows}]}
    path = ROOT / "trials" / "manifests" / options.out
    path.write_text(json.dumps(bundle, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {path.name} cases {len(rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
