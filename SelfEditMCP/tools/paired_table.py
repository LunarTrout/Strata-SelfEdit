"""Both-sides error comparison across all paired folders, with control contribution."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'trials/step-lab'


def main():
    out = []
    for folder in sorted(LAB.glob('paired-*-L31')):
        rows = {}
        for f in sorted(folder.glob('*.scores')):
            rows[f.stem.split('-', 1)[0]] = json.loads(f.read_text())
        arms = set()
        for v in rows.values():
            arms |= set(v)
        table = {a: [round(float(rows[s][a]), 3) for s in sorted(rows) if a in rows[s]] for a in sorted(arms)}
        out.append(dict(folder=folder.name, sides=sorted(rows), arms=table))
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()