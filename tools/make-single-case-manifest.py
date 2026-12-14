"""Emit a manifest holding ONE case lifted from an existing manifest, provenance intact.

Why filter rather than re-author. The instruction text and the hidden tests inside a built manifest have
already been through the portability passes that made them runnable -- de_app() rewriting /app paths, the
YAML block-scalar reader that accepted |, |-, |+ and > and their chomp variants, the flat-reply handling
in _action. Re-typing a single case would either repeat that machinery or silently drop it. Filtering
copies the finished artefact instead.

Usage:  python tools/make-single-case-manifest.py SOURCE.json CASE_ID OUT.json [note]

Example (the pending measurement): tb-relu-extraction was graded INVALID in trial 2022a7af on a budget
wall -- finish 'length', completion 20756 against a 24000 ceiling, half-written repro.py at step 10 --
and its ceiling has since been raised to 48000 in make-frontier-hard-manifest.py but never re-run.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def find_case(manifest: dict, case_id: str) -> dict:
    """Locate one case under either manifest shape (top-level cases or groups)."""
    for case in manifest.get("cases") or []:
        if case.get("id") == case_id:
            return case
    for group in manifest.get("groups") or []:
        for case in group.get("cases") or []:
            if case.get("id") == case_id:
                # Carry the group's defaults too -- driver and graders live there, not on the case.
                return dict(case, _defaults=group.get("defaults"))
    raise SystemExit(f"{case_id} not found; present: {present_ids(manifest)}")


def present_ids(manifest: dict) -> str:
    ids = [c.get("id") for c in (manifest.get("cases") or [])]
    for group in manifest.get("groups") or []:
        ids.extend(c.get("id") for c in (group.get("cases") or []))
    return ", ".join(str(i) for i in ids if i)


def main() -> int:
    args = sys.argv[1:]
    if len(args) < 3:
        print(__doc__)
        return 2
    source, case_id, out_rel = args[0], args[1], args[2]
    note = args[3] if len(args) > 3 else ""

    src_path = Path(source)
    if not src_path.is_absolute():
        src_path = ROOT / src_path
    manifest = json.loads(src_path.read_text(encoding="utf-8"))
    case = find_case(manifest, case_id)
    defaults = case.pop("_defaults", None)

    # Force a fresh leg when STRATA_FORCE_FRESH is set. Trial 4e9f7db3afc2a98904f38ac4 returned all
    # five cases cached:true with base_generated 0 and elapsed_s 0.52 -- it measured nothing, because
    # the only thing that had changed was runner CODE while case_key hashes case fields, not code.
    # A flag is the minimal way to demand one fresh observation without invalidating every cache.
    # STRATA_STEP_TOKENS raises the PER-REQUEST allowance, which is not the case ceiling. Trial 8436d64f
    # died at step 1 with finish_reason length because input.step_tokens was 6 000 and the new checkpoint's
    # xhigh thinking consumed all of it before emitting an action (repro: ask 320 -> length at 320 with the
    # content cut mid-sentence; ask 48000 -> stop at 38 617). Raising it changes no task text and no oracle.
    # STRATA_CASE_CEILING raises the per-case token ceiling. Two relu legs on this checkpoint ended at exactly
    # 48 000, which means exhaustion rather than reasoning failure — so whether a larger ceiling changes the
    # outcome is the question this flag answers. It alters budget, not task or oracle text.
    # STRATA_CASE_STEPS raises max_steps. Trial b5bed478 used all twelve permitted steps while spending only
    # 32 200 of a 60 000 ceiling, so for this case the STEP count bound the episode and tokens did not — which
    # makes steps the one variable worth moving next, keeping the ceiling unchanged.
    if os.environ.get("STRATA_CASE_STEPS"):
        case.setdefault("input", {})["max_steps"] = int(os.environ["STRATA_CASE_STEPS"])

    if os.environ.get("STRATA_CASE_CEILING"):
        case["max_tokens"] = int(os.environ["STRATA_CASE_CEILING"])

    if os.environ.get("STRATA_STEP_TOKENS"):
        case.setdefault("input", {})["step_tokens"] = int(os.environ["STRATA_STEP_TOKENS"])

    if os.environ.get("STRATA_FORCE_FRESH"):
        case.pop("fresh_replay", None)
        case["fresh_replay"] = True   # CASE level -- trials_runner reads case.get("fresh_replay")

    group = {"id": case_id.replace("-", "_"), "cases": [case]}
    if defaults:
        group["defaults"] = defaults

    out_path = Path(out_rel)
    if not out_path.is_absolute():
        out_path = ROOT / out_rel
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "name": f"{case_id}-only",
        # diagnostic, not capability: one case cannot satisfy a criterion that wants 2 wins.
        "promotion": manifest.get("promotion") or "diagnostic",
        "note": note or (f"Single-case extraction of {case_id} from {src_path.name}, so its ceiling can be "
                         f"retested without paying for the other cases in that packet."),
        "source": str(src_path.relative_to(ROOT)) if src_path.is_relative_to(ROOT) else source,
        "reasoning_effort": manifest.get("reasoning_effort", "max"),
        "budget": manifest.get("budget") or {"max_total_tokens": 420000},
        "groups": [group],
    }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    steps = (case.get("input") or {}).get("max_steps")
    print(f"wrote {out_path}")
    print(f"  case={case_id} max_tokens={case.get('max_tokens')} steps={steps} "
          f"held_out={case.get('held_out')} fresh_replay={case.get('fresh_replay')}")
    print(f"  task={len((case.get('input') or {}).get('task', ''))} chars  "
          f"files={sorted((case.get('input') or {}).get('files') or {})}  "
          f"defaults={'yes' if defaults else 'no'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
