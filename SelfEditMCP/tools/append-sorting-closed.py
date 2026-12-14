"""Append the closed sorting measurement to the experience document (idempotent).

Usage:  python tools/append-sorting-closed.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## word_sorting-0 закрыт: 47 пар дают 72 ± 68 и симметричные вердикты"

SECTION = f"""{MARKER}

При α=+20 на `word_sorting-0` накоплено **47 comparable пар**: token differences mean **72**, SE **68** (~1σ);
вердикты **5 win / 5 loss / 37 tie**, failures по одному с обеих сторон в свежем батче. Оба канала (verdict и
token) try'ны at volume → кейс больше не несёт информации об этой дозе.

Практическое следствие: не запускать новые sorting-замеры для проверки правок; использовать ordered-семьи
(orientation/sequencing), где harm manifested, и держать sorting как sanity-check только для регрессий.
Инструменты: `tools/summarise-tagged-runs.py`, `tools/count-failures-per-side.py`.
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
