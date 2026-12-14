"""Is the run-to-run spread an ordering artifact? Compare rep0 vs rep1 per arm."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'trials/step-lab'


def main():
    out = []
    for folder in sorted(LAB.glob('paired-*-L31')):
        rows = {}
        for f in sorted(folder.glob('*.scores')):
            side, rep = f.stem.split('-')
            rows[(side, int(rep))] = json.loads(f.read_text())
        arms = sorted({a for v in rows.values() for a in v})
        diffs = {a: round(float(rows[('good', 0)][a] - rows[('bad', 1)][a]), 3) for a in arms
                 if ('good', 0) in rows and ('bad', 1) in rows}
        out.append(dict(folder=folder.name, arm_diff_rep0good_minus_rep1bad=diffs))
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()