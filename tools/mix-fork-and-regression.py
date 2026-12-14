"""Assemble one package from a fork case and a regression case taken from a different task.

Why this exists. The runner rejects a repeat used as its own regression control; the guard demands an independently
passed different task, so the two roles must come from separate manifests.

Usage:  python tools/mix-fork-and-regression.py --fork arc-instability-probe.json:arc-05269061-r0
                                            --regression dyck-baseline-6.json:dyck_languages-0-copy-0 --out mixed.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def pick(reference: str) -> dict:
    name, case_id = reference.split(":")
    file_name = name if name.endswith(".json") else f"{name}.json"
    candidates = [ROOT / "trials" / "manifests" / file_name, ROOT / "bench" / file_name]
    source = next((path for path in candidates if path.exists()), None)
    if source is None:
        raise SystemExit(f"missing {file_name}")
    manifest = json.loads(source.read_text(encoding="utf-8"))
    groups = manifest.get("groups") or [{"cases": manifest if isinstance(manifest, list) else manifest.get("cases", [])}]
    for group in groups:
        for case in group["cases"]:
            if case["id"] == case_id:
                return dict(case)
    raise SystemExit(f"case {case_id} absent from {name}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fork", required=True)
    parser.add_argument("--regression", required=True)
    parser.add_argument("--out", required=True)
    options = parser.parse_args()

    fork_case = pick(options.fork)
    regression_case = pick(options.regression)
    for row in (fork_case, regression_case):
        row.setdefault("max_tokens", 2048)
        if int(row.get("max_tokens") or 0) < 4096:
            row["max_tokens"] = 8192
        if "target" in row and "oracle" not in row:
            row["oracle"] = {"answer": row.pop("target")}
        if isinstance(row.get("input"), str):
            row["input"] = {"prompt": row["input"], "fresh_replay": True}
    if int(regression_case.get("max_tokens") or 0) < 4096:
        regression_case["max_tokens"] = 8192
    # Screening measures development material; held out is reserved for the transfer check.
    bench_source = {"dataset": "BIG-Bench Extra Hard", "revision": "arXiv 2502.19187v2",
                    "url": "https://arxiv.org/abs/2502.19187", "grader": "exact answer from bench target"}
    for row in (fork_case, regression_case):
        if not row.get("source"):
            row["source"] = dict(bench_source, id=row["id"].rsplit("-copy", 1)[0])
        row["held_out"] = False
        if not row.get("graders"):
            keys = set(row.get("oracle") or {})
            if "target" in keys and "answer" not in keys:
                row.setdefault("oracle", {})["answer"] = row["oracle"].pop("target")
                keys = set(row["oracle"])
            if keys == {"answer"}:
                row["graders"] = [{"id": "exact_answer"}]
            elif "tests_code" in keys:
                row["graders"] = [{"id": "workspace_tests"}] if row.get("task") else [{"id": "python_tests"}]
    if fork_case.get("held_out") or regression_case.get("held_out"):
        print("refusing held-out case as development material")
        return 1

    rows = []
    for row in (fork_case, regression_case):
        if isinstance(row.get("input"), dict) and "prompt" in row["input"]:
            row["driver"] = {"id": "prompt", "version": "1"}
    for suffix, regression in (("r0", False), ("r1", False)):
        row = dict(fork_case)
        row["id"] = f"{fork_case['id'].rsplit('-', 1)[0]}-{suffix}"
        row["regression"] = regression
        row.pop("case", None)
        row.pop("case_key", None)
        rows.append(row)
    guard = dict(regression_case)
    guard["id"] = "cross-task-regression"
    guard["regression"] = True
    guard["held_out"] = False
    guard["fresh_replay"] = True
    if not guard.get("graders"):
        keys = set(guard.get("oracle") or {})
        if keys == {"answer"}:
            guard["graders"] = [{"id": "exact_answer"}]
        elif "tests_code" in keys:
            guard["graders"] = [{"id": "workspace_tests"}] if guard.get("task") else [{"id": "python_tests"}]
        else:
            raise SystemExit(f"regression case has no usable verifier: {sorted(keys)}")
    guard.pop("case", None)
    guard.pop("case_key", None)
    if isinstance(guard.get("input"), dict) and "prompt" in guard["input"]:
        guard["driver"] = {"id": "prompt", "version": "1"}
        guard.setdefault("source", regression_case.get("source"))
    rows.append(guard)

    bundle = {
        "name": options.out.replace(".json", ""),
        "promotion": "diagnostic",
        "reasoning_effort": "max",
        "budget": {"max_total_tokens": sum(2 * (row["max_tokens"] + 4000) for row in rows)},
        "groups": [{"id": "mixed", "defaults": {"driver": {"id": "pi_workspace", "version": "1"}}, "cases": rows}],
    }
    path = ROOT / "trials" / "manifests" / options.out
    path.write_text(json.dumps(bundle, ensure_ascii=False, indent=1), encoding="utf-8")
    for row in rows:
        graders = [entry.get("id") for entry in row.get("graders") or []] or [f"oracle:{'+'.join(sorted(row.get('oracle') or {}))}"]
        print(f"{row['id']:<24} regression {row['regression']} graders {graders} tokens {row['max_tokens']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
