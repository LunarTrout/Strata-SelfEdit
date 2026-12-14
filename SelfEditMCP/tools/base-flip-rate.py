"""Count, per case, how often the base leg verdict differs between independent trials.

Scans trials/*/result.json for phase=='verdict' rows with adapter proof 'off' on the base side.
Usage: python tools/base-flip-rate.py
"""
import glob
import json
from collections import defaultdict


def main() -> None:
    votes = defaultdict(list)
    for path in glob.glob('trials/*/result.json'):
        try:
            d = json.load(open(path, encoding='utf-8-sig'))
        except Exception:
            continue
        rows = d.get('cases') or d.get('pairs') or []
        for c in rows:
            case, verdict = c.get('case'), c.get('verdict')
            if not case or not verdict:
                continue
            proof = c.get('adapter_proof')
            base_off = isinstance(proof, dict) and proof.get('base') == ['off']
            if base_off and verdict in ('pass', 'fail', 'loss', 'win', 'tie', 'both_failed'):
                votes[case].append((path.split('\\')[-2], verdict))
    total = flips = 0
    for case, entries in sorted(votes.items()):
        verdicts = {v for _, v in entries}
        multi = len(entries) > 1
        total += 1
        if multi and len(verdicts) > 1:
            flips += 1
        print(f"{case}: n={len(entries)} verdicts={sorted(verdicts)}")
    print(json.dumps({"cases": total, "cases_with_conflicting_verdicts": flips,
                      "rate": round(flips / total, 4) if total else None}))


if __name__ == "__main__":
    main()