"""Append the corrected mechanism chain to the experience document (idempotent).

Usage:  python tools/append-mechanism-chain.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Итоговая цепочка механизма при α=+20"

SECTION = f"""{MARKER}

1. **Ретракция.** Claims «перестановка» и «инверсия» на ordering-семье сняты: `substring-order-check` не нашёл ни
   expected, ни reversed подстроку → извлечение позиций из свободного текста невалидно.
2. **Факт из content.** candidate даёт `**[Bob]**`, его base — `**[Bob, Emma, Jason]**`; классификация по последней
   bracketed строке: **13/13** failures = `1_of_3` → дефект единый: incomplete answer set.
3. **Длина не разделяет.** coding failing 1423/1458 против passing 1539/1546 симв.; ordering наоборот (885 vs 832)
   → truncation-объяснение снято.
4. **Синтаксис валиден.** 48/48 candidate-ответов parse'ятся независимо от исхода → damage семантический; грейдеры
   дают assertion failures, а не interpreter errors.

Итого механизм harms при α=+20: неверная логика направления/состава ответа при полностью корректной форме. Вердикты:
coding rate 0.457 [0.322, 0.598], ordering 13/30 против 0/18 (P=9.7e-9). Инструменты: `show-failing-tail.py`,
`substring-order-check.py`, `classify-answer-completeness.py`, `length-by-outcome.py`,
`syntax-validity-by-outcome.py`.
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
