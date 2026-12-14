"""Append the failure-kind classification to the experience document (idempotent).

Usage:  python tools/append-mechanism-classification.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Классификация сбоев по дозам: systematic bias против scattered noise"

SECTION = f"""{MARKER}

| доза | failing legs | разбивка по kind |
|---|---|---|
| **+20** batch 1 | 11 | assert_right **8**, assert_up 2, code_error 1 |
| **+20** batch 2 | 11 | assert_right **6**, assert_up 2, assert_left 1, code_error 2 |
| −8 | 3 | right / up / down — по одному |
| −20 | 4 | right / left / down |

**Где смотреть.** Grader detail лежит в `trials/<id>/pairs.partial.json` (`base_graders`/`candidate_graders[].detail`);
`result.json` его не содержит, а `runner.log` у этих триалов пуст (0 строк). Инструмент:
`tools/classify-failure-kinds.py`.

**Чтение.** Повторяющиеся identical assertions на положительной дозе = **systematic bias** в применении direction
(один и тот же mirrored board), тогда как по одному failure в разных направлениях у отрицательных доз = ordinary
run variation. Это отделяет harm правки от шума кейса и даёт проверяемое предсказание для других
direction-sensitive задач.
"""


def main() -> int:
    text = DOC.read_text(encoding="utf-8")
    if MARKER in text:
        print("already present, nothing appended")
        return 0
    DOC.write_text(text.rstrip("\n") + "\n\n" + SECTION, encoding="utf-8")
    print(f"appended {len(SECTION)} characters")
    return 0


if __name__ == "__main__":
    sys.exit(main())
