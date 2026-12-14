"""Emit a three-case BBEH package whose bare verdicts get measured repeatedly, to find a stable surface.

Why this exists. word_sorting-1 passed three times and failed four on fresh legs at temperature 0, so its
verdict carries 40-60% uncertainty and cannot evidence an edit -- two rank-1 directions scored win then loss
on it within hours. Judging anything therefore needs cases whose BARE verdict does not move, and 'stable' has
to be measured rather than assumed: the same manifest re-run three times gives each case three observations.

Three cases per packet because one to three survive the lease flakiness recorded in this session, while six-case
packets died on URLError 10061. Prompts and targets are copied verbatim from bench/bbeh-hard.json.

Usage:  python tools/make-stability-manifest.py [--out NAME.json]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "bench" / "bbeh-hard.json"


def main() -> None:
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    entries = list(data.get("cases") or [])
    for group in data.get("groups") or []:
        entries.extend(group.get("cases") or [])
    picked = entries[:3]
    if len(picked) < 3:
        raise SystemExit(f"need three cases, found {len(entries)}")

    cases = []
    for entry in picked:
        inp = entry.get("input")
        prompt = inp.get("prompt") if isinstance(inp, dict) else inp
        answer = entry.get("target") or (entry.get("oracle") or {}).get("answer")
        case = {"id": entry["id"], "held_out": True, "fresh_replay": True,
                "input": {"prompt": prompt},
                "oracle": {"answer": answer},
                "max_tokens": int(entry.get("max_tokens") or 8192)}
        cases.append(case)

    name = "stability-bbeh-three"
    if "--out" in sys.argv:
        name = sys.argv[sys.argv.index("--out") + 1]
    out = ROOT / "trials" / "manifests" / f"{name}.json"
    out.write_text(json.dumps({
        "name": name,
        "promotion": "diagnostic",
        "note": ("Three BBEH cases copied verbatim from bench/bbeh-hard.json, re-run to measure how often "
                 "each bare verdict holds. Identifies the surface where noise is smaller than an edit."),
        "source": str(SOURCE.relative_to(ROOT)) + " (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
        "reasoning_effort": "max",
        "budget": {"max_total_tokens": 40000},
        "groups": [{"id": "stability",
                    "defaults": {"driver": {"id": "prompt", "version": "1"},
                                 "graders": [{"id": "contains"}]},
                    "cases": cases}],
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"wrote {out}")
    for case in cases:
        answer = (case.get("oracle") or {}).get("answer")
        print(f"  {case['id']:<24} prompt={len(str(case['input']['prompt'])):>5} chars  "
              f"max_tokens={case['max_tokens']}  fresh_replay=True  answer={str(answer)[:30]!r}")


if __name__ == "__main__":
    main()
