"""Append capture-based alignment findings and the channel correction to the document (idempotent).

Usage:  python tools/append-alignment-findings.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Alignment состояний с direction'ами правок: мал везде (≤0.042), позиционно и family-инвариантен"

SECTION = f"""{MARKER}

| промпт (layer 23, дословно) | позиция | hand +20 | CAA ±8 | before norm |
|---|---|---|---|---|
| `regression-2048-move` (194 токенов) | 194 | −0.0059 | +0.0068 | 2.92 |
| то же | 195 | +0.0296 | −0.0169 | 3.04 |
| то же | 196 | +0.0416 | −0.0251 | 3.89 |
| `word_sorting-1` (461 симв., lexical) | 166 (граница) | −0.0112 | −0.0254 | 3.35 |

Выводы: (1) rank-1 сдвиг ∝ projection → при |cos| ≤ 0.042 Effects малые, что объясняет ties в paired-триалах;
(2) выравнивание **растёт вдоль генерации** (правки сильнее там, где формируется ответ); (3) величины **не различают
семьи** → геометрия состояния не предсказывает полезные правки (согласуется с lexical-null 0/19 и сортировкой 5/5).

Коррекция канала: decode-capture **доступен** на резиденте — позиция должна быть ≥ len(tokens) (194 работает с
max_new 8; 204 отклонён, потому что генерация завершилась раньше). prefill-diagnostic требует позицию **внутри**
промпта (190), его logit-канал отвергнут из-за шума. Инструменты: `tools/capture-displacement.py`,
`tools/mk-tokens-from-json.py`, `tools/rank-bench-by-length.py`. Журналы: `fe561c3e…`, `22556f8c…`, `31064258…`,
`b5b2f87f…`.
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
