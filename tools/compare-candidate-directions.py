"""Compare fitted directions from different layers to see whether they encode the same difference.

Why this exists. If several layers capture the same contrast, screening can start with one factor instead of many.

Usage:  python tools/compare-candidate-directions.py --proposal A.json B.json C.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proposal", nargs="+", required=True)
    options = parser.parse_args()

    vectors = []
    for path in options.proposal:
        data = json.loads((ROOT / path).read_text(encoding="utf-8"))
        vectors.append((Path(path).stem, np.asarray(data["right"], dtype=np.float32)))
    for index, (name_a, vector_a) in enumerate(vectors):
        for name_b, vector_b in vectors[index + 1:]:
            cosine = float(np.dot(vector_a, vector_b) / (np.linalg.norm(vector_a) * np.linalg.norm(vector_b)))
            print(f"{name_a} vs {name_b}: cosine {cosine:+.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
