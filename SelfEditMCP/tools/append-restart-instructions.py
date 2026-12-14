"""Append the layer-fifteen restart instructions with both port options, refusing to duplicate.

Usage:  python tools/append-restart-instructions.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Как запустить слой 15 (проверено, ничего не запущено)"

ADDENDUM = MARKER + """

**Вариант B (без правок сессии, рекомендуется).** Остановить резидентный движок (pid 17996, GPU 16224/16384 MiB), затем:

    lease-server\\start-l15-p8085.ps1 -Config config-l15-p8083-swift.json

Порт 8083 остаётся тем, что ждёт `mcp.json` (`STRATA_TRIAL_SERVER`), так tooling сессии не осиротевает.

**Вариант A (порт 8085).** Тот же скрипт без `-Config`, но тогда нужно править `STRATA_TRIAL_SERVER` в `%USERPROFILE%\\.pi\\agent\\mcp.json` и перезапустить MCP — это теряет текущий контекст (~1.5 мин префилла).

Что уже проверено: конфиги валидны (53 токена, 0 проблем, trailing `--expert-cache-per-layer`), native указывает на Swift IQ3_XXS trunk, startup/factored описывают слой 15 ранга 4, launcher splat'ит args корректно, lock-файлы stale (pid'ы мертвы). Ожидаемый эффект per-layer политики: hits ~21% вместо измеренных 1.2–2.0%.

После запуска: adapters `2eb2f4c1`/`b3fbfaa6`/`c50c90fe` нацелены на `blk.23.attn_output` и станут неприменими — нужны свежие зонды на слое 15 (`probe_activations`, затем `make_direction`), что открывает подгонку из means там.
"""


def main() -> int:
    text = DOC.read_text(encoding="utf-8")
    if MARKER in text:
        print(f"already present ({len(text.splitlines())} lines); not appending twice")
        return 0
    DOC.write_text(text.rstrip() + "\n\n" + ADDENDUM + "\n", encoding="utf-8")
    after = DOC.read_text(encoding="utf-8")
    print(f"appended; lines now {len(after.splitlines())}, marker count {after.count(MARKER)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
