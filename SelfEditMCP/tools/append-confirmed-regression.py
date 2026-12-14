"""Append the confirmed positive-dose regression to the experience document (idempotent).

Usage:  python tools/append-confirmed-regression.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Подтверждённая регрессия: α=+20 на prompt-кейсе (32 пары)"

SECTION = f"""{MARKER}

**Факт.** Два независимых batch'а по 16 пар на `regression-2048-move` (prompt, ceiling 2200) при α=**+20**
(`c50c90fe`): первый — 0 win / **9 loss** / 6 tie / 1 both_failed; репликация `a88f0577` — 1 win / **8 loss** /
6 tie / 1 both_failed. Совместно **32 пары: 17 loss против 1 win**. Baseline без адаптера (`0df30191`) pass'ил
4/4 fresh ноги → потери не могут быть шумом кейса.

**Cost при этом смещён, но в другую сторону:** differences mean −146, sd 130, SE 38 (−3.9σ) — кандидат тратит
меньше токенов, но чаще не проходит тесты. Значит «дешевле» и «лучше» здесь расходятся.

**Следствие по правилам приёмки.** Это направление **нельзя продвигать** (подтверждённая регрессия останавливает
продвижение); адаптер `c50c90fe` остаётся только как контроль. Также это первый факт сессии, что ранг-правки
здесь способны на вред, а не merely inert. Инструменты: `tools/make-core-tagged-manifest.py`,
`tools/summarise-tagged-runs.py`.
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
