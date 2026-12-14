"""Predict pre-run risk: does the edit collapse answer length on cases where base passes?

Reads job results saved under trials/jobs/*.json (quick_eval rows carry base_tokens/candidate_tokens).
Usage: python tools/truncation-guard.py [ratio_threshold]
Flags cases where candidate_tokens < ratio * base_tokens while base_passed is true.
Measured example: 56 vs 192 (ratio 0.29) and 57 vs 192 (0.30) both produced losses.
"""
import glob
import json


def main() -> None:
    threshold = float(__import__('sys').argv[1]) if len(__import__('sys').argv) > 1 else 0.5
    flagged = []
    for path in glob.glob('trials/jobs/*.json'):
        try:
            d = json.load(open(path, encoding='utf-8-sig'))
        except Exception:
            continue
        res = d.get('result') or {}
        for row in res.get('rows', []) or []:
            base, cand = row.get('base_tokens'), row.get('candidate_tokens')
            if isinstance(base, int) and isinstance(cand, int) and base > 0 and row.get('base_passed'):
                ratio = cand / base
                if ratio < threshold:
                    flagged.append({"job": path.split('\\')[-1], "case": row.get('case'),
                                    "base_tokens": base, "candidate_tokens": cand,
                                    "ratio": round(ratio, 3), "verdict": row.get('verdict')})
    print(json.dumps({"threshold": threshold, "flagged": flagged}, indent=2))


if __name__ == "__main__":
    main()