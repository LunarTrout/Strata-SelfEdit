"""Rank official dev cases by verdict stability across stored trials (no generation).

Usage: python tools/stable-verdict-cases.py [min_trials]
Prints cases whose verdicts are unanimous over >= min_trials independent trials.
"""
import glob
import json
import sys
from collections import defaultdict


def main() -> None:
    minimum = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    votes = defaultdict(list)
    for path in glob.glob('trials/*/result.json'):
        try:
            d = json.load(open(path, encoding='utf-8-sig'))
        except Exception:
            continue
        for pair in d.get('pairs') or []:
            case, verdict = pair.get('case'), pair.get('verdict')
            trial = path.split('\\')[-2]
            if case and verdict and (trial, case) not in votes[case]:
                votes[case].append((trial, verdict))
    stable = [(c, sorted({v for _, v in e}), len(e)) for c, e in votes.items() if len(e) >= minimum]
    unanimous = [x for x in stable if len(x[1]) == 1]
    print(json.dumps({"cases_total": len(votes),
                      "with_min_trials": len(stable),
                      "unanimous": [{"case": c, "verdict": v[0], "trials": n} for c, v, n in sorted(unanimous, key=lambda t: -t[2])]},
                     indent=2))


if __name__ == "__main__":
    main()