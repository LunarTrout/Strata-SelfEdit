"""Append the layer-gate fact to the experience document (idempotent).

Usage:  python tools/append-layer-gate-fact.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Гейт слоя: authoring free, mismatch молчит до request time"

SECTION = f"""{MARKER}

**Что проверено в коде.** `write_adapter` (server.py ~L404-416) отвергает tensor чужого слоя **по умолчанию**;
`allow_any_layer=True` (или env `SELFEDIT_ALLOW_ANY_LAYER`) разрешает построение, и комментарий прямо говорит:
mismatch остаётся silent до request time → HTTP 500 и void нога. Значит адаптер `8f92ca1b…` для `blk.35` —
настоящий артефакт, применимый только когда движок работает на слое 35.

**Готовность ничего не доказывает.** `plan_trial` для того же адаптера вернул `status: ready` → readiness не
содержит информации о соответствии резидентному capture; цитировать её как evidence применимости нельзя.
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
