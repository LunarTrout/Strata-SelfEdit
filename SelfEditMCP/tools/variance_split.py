"""How much of the observed spread comes from side, arm, or rep? (CPU only.)"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'trials/step-lab'
import numpy as np


def main():
    out = []
    for folder in sorted(LAB.glob('paired-*-L31')):
        vals = {}
        for f in sorted(folder.glob('*.scores')):
            side, rep = f.stem.split('-')
            d = json.loads(f.read_text())
            for arm, v in d.items():
                vals.setdefault(arm, {})[(side, int(rep))] = float(v)
        rows = {}
        for arm, d in vals.items():
            arr = np.array(list(d.values()))
            rows[arm] = dict(mean=round(float(arr.mean()), 3), sd=round(float(arr.std()), 3))
        overall = np.concatenate([np.array(list(d.values())) for d in vals.values()])
        out.append(dict(folder=folder.name, arms=rows, total_sd=round(float(overall.std()), 3)))
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()