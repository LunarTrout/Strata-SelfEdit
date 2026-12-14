"""Does the forced choice flip even when the logit gap moves? Uses stored arm logits."""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'trials/step-lab'


def main():
    out = []
    for folder in sorted(LAB.glob('paired-*-L31')):
        arms = {}
        for f in folder.glob('*.scores'):
            arms[f.stem] = json.loads(f.read_text())
        if not arms:
            continue
        rows = {k: v for k, v in arms.items()}
        def spread(prefix):
            vals = []
            for v in rows.values():
                for arm, val in v.items():
                    if arm.startswith(prefix) and isinstance(val, (int, float)):
                        vals.append(float(val))
            return (max(vals) - min(vals)) if len(vals) > 1 else None
        pos, neg, rnd, good = spread('positive'), spread('negative'), spread('random'), spread('good')
        base_spread = spread('base')
        sham_spread = spread('sham')
        out.append(dict(folder=folder.name, n_arms=len(rows),
                        spread_pos=pos, spread_neg=neg, spread_random=rnd, spread_good=good,
                        spread_base=base_spread, spread_sham=sham_spread))
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()