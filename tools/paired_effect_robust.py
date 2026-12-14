"""Order-averaged effect vs control for every paired folder (CPU only)."""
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
        per_rep = []
        for rep in (0, 1):
            g, b = rows.get(('good', rep)), rows.get(('bad', rep))
            if not g or not b:
                continue
            eff = (g['positive'] - g['sham']) - (b['positive'] - b['sham'])
            ctl = (g['random'] - g['sham']) - (b['random'] - b['sham'])
            per_rep.append(dict(rep=rep, effect=round(float(eff), 3), control=round(float(ctl), 3)))
        if per_rep:
            mean_eff = sum(r['effect'] for r in per_rep) / len(per_rep)
            mean_ctl = max(abs(r['control']) for r in per_rep)
            out.append(dict(folder=folder.name, reps=per_rep,
                            mean_effect=round(mean_eff, 3), max_control=round(mean_ctl, 3),
                            survives=bool(abs(mean_eff) > mean_ctl and all(
                                (r['effect'] > 0) == (per_rep[0]['effect'] > 0) for r in per_rep))))
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()