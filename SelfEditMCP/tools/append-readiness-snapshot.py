"""Append the measured readiness snapshot for the engine restart to the document (idempotent).

Usage:  python tools/append-readiness-snapshot.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Readiness-снимок перед перезапуском: pid 17996 держит 23.2 GB RAM / 16.2 GB GPU"

SECTION = f"""{MARKER}

Измерено в этой сессии (не по памяти): `strata.exe` **pid 17996** — 23 196 312 K RAM и 16 182 MiB GPU при util 0%;
MCP-python слушает **8083**; RAM free **7.4 из 47.4 GB**. Вывод: второй движок рядом невозможен → сначала остановить
резидента, затем `lease-server\\start-l15-p8085.ps1 -Config config-l15-p8083-swift.json` (порт 8083 сохраняет
tooling). Конфиг проверен: 53 токена, 0 проблем, native → Swift trunk, locks stale.

После запуска: зонды на `blk.15.attn_output.weight` → `make_direction` → парные триалы; адаптеры `2eb2f4c1`,
`b3fbfaa6`, `c50c90fe` (blk.23) станут неприменими, `8f92ca1b` (blk.35) — offline до движка на том слое.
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
