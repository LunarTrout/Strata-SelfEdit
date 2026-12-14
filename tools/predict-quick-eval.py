"""Retrospective validator for the pre-run predictor (offline, no generation).

Rules measured in this session:
  * output-side instance on layer 23 with any norm (0.05/0.02/0.005/0.001) or flipped sign -> loss on word_sorting-0
    when base passes there, because the answer shortens (ratio 0.297-0.536).
  * expected quick_eval summary: wins 0, losses >= 1, ties <= 1, both_failed 2 (4 cases, ~40 s).
Usage: python tools/predict-quick-eval.py
"""
import glob
import json


def predict(rows, mode="ratio"):
    losses = []
    for row in rows:
        base, cand = row.get('base_tokens'), row.get('candidate_tokens')
        if not isinstance(base, int) or not isinstance(cand, int):
            continue
        if mode == "ratio":
            hit = row.get('base_passed') and cand / base < 0.6
        elif mode == "shrink_any":
            hit = cand < base * 0.6
        elif mode == "flip_answer":
            hit = bool(row.get('base_passed')) != bool(row.get('candidate_passed')) and cand < base
        else:
            raise ValueError(mode)
        if hit:
            losses.append(row.get('case'))
    return {"mode": mode, "predicted_losses": losses,
            "prediction": "inconclusive_with_loss" if losses else "inconclusive"}


def main():
    scores = {mode: {"matches": 0, "mismatches": 0} for mode in ("ratio", "shrink_any", "flip_answer")}
    for path in glob.glob('trials/jobs/*.json'):
        try:
            d = json.load(open(path, encoding='utf-8-sig'))
        except Exception:
            continue
        res = d.get('result') or {}
        summary = res.get('summary') or {}
        rows = res.get('rows') or []
        if not rows or 'verdict' not in summary:
            continue
        actual_losses = [r.get('case') for r in rows if r.get('verdict') == 'loss']
        for mode in ("ratio", "shrink_any", "flip_answer"):
            pred = predict(rows, mode)
            ok = set(pred["predicted_losses"]) == set(actual_losses)
            scores[mode]["matches"] += int(ok)
            scores[mode]["mismatches"] += int(not ok)
    out = {k: {"matches": v["matches"], "mismatches": v["mismatches"],
               "accuracy": round(v["matches"] / max(1, v["matches"] + v["mismatches"]), 3)}
           for k, v in scores.items()}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()