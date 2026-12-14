"""Predict counted-harness effect of an edit BEFORE the long run, from measured inputs only.

Usage:
  python tools/predict-harness-effect.py --ratio <opposite_pooled> <within_ctrl...> \
      [--sign-delta <fastloop_cand_pass - fastloop_base_pass>] [--legacy-rank1]

Encodes rules measured in this session (lessons 70-84):
  * ratio gate: confirmation requires opposite_pooled > every within-class control (consistency-ratio.py).
  * legacy rank-1 output projection -> preflight rejects ("Expansive projector"), so the trial cannot run at all.
  * fast-loop verdicts do NOT transfer to counted harness (lesson 70) -> sign delta is reported, never used as proof.
  * base is nondeterministic between trials and promotion legs regenerate base (lesson 83) -> single-trial wins stay unconfirmed.
"""
import argparse
import json


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ratio", nargs="+", type=float, required=True)
    ap.add_argument("--sign-delta", type=float, default=None)
    ap.add_argument("--legacy-rank1", action="store_true")
    a = ap.parse_args()
    opp, controls = a.ratio[0], a.ratio[1:]
    ratio_ok = bool(controls) and all(opp > c for c in controls)
    runnable = not a.legacy_rank1
    prediction = "NOT_RUNNABLE_preflight" if not runnable else (
        "UNCONFIRMED_AT_BEST" if not ratio_ok else "CANDIDATE_FOR_CONFIRMATION")
    print(json.dumps({
        "opposite_pooled": opp,
        "within_controls": controls,
        "ratio_gate_pass": ratio_ok,
        "legacy_rank1": a.legacy_rank1,
        "sign_delta_fastloop": a.sign_delta,
        "fastloop_counts_as_proof": False,
        "prediction": prediction,
        "required_next": ["pack factored (build_projection_program + pack_factored_adapter)",
                          "counted paired trial with fresh base legs",
                          "ABBA confirmation on one runtime"],
    }, indent=2))


if __name__ == "__main__":
    main()