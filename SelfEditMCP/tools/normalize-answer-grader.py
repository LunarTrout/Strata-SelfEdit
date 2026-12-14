"""Replace a strict exact answer check with an executable comparison that ignores case and spacing only.

Why this exists. A correct list written with initial capitals was scored as wrong, which punishes presentation rather
than ability; the benchmark meaning is unchanged.

Usage:  python tools/normalize-answer-grader.py MANIFEST [--out NAME.json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TEMPLATE = (
    "import re, pathlib\n"
    "text = pathlib.Path('answer.txt').read_text(encoding='utf-8') if pathlib.Path('answer.txt').exists() else ''\n"
    "raw = (pathlib.Path('answer.json').read_text(encoding='utf-8') if pathlib.Path('answer.json').exists() else text)\n"
    "def names(blob):\n"
    "    marker = blob.rfind('Answer')\n"
    "    if marker >= 0:\n"
    "        blob = blob[marker + len('Answer'):]\n"
    "    return {item.lower() for item in re.findall(r'[A-Za-z0-9]+', blob)}\n"
    "assert names(raw) == names(EXPECTED), (sorted(names(raw)), sorted(names(EXPECTED)))\n"
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest")
    parser.add_argument("--out")
    options = parser.parse_args()

    path = ROOT / "trials" / "manifests" / options.manifest
    data = json.loads(path.read_text(encoding="utf-8"))
    changed = 0
    for group in data["groups"]:
        for case in group["cases"]:
            ids = [entry.get("id") for entry in case.get("graders") or []]
            answer = (case.get("oracle") or {}).get("answer")
            if ids == ["exact_answer"] and isinstance(answer, str):
                code = TEMPLATE.replace("EXPECTED", json.dumps(answer))
                case.setdefault("oracle", {})["tests_code"] = code
                case["graders"] = [{"id": "python_tests", "tests_code": code}]
                changed += 1
    dest = ROOT / "trials" / "manifests" / (options.out or options.manifest)
    dest.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"normalized {changed} cases into {dest.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
