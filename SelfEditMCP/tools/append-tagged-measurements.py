"""Append the tagged-measurement findings to the experience document (idempotent).

Usage:  python tools/append-tagged-measurements.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Независимые замеры одного кейса: measurement_tag и шум дельт"

SECTION = f"""{MARKER}

**Что блокировало замеры.** `case_key` кейса **не участвует** в cache-identities: payload хэширует driver, input,
oracle, max_tokens, effort, budget, model, server, sampling, identity, adapter. Поэтому репликации одного verbatim
кеда давали `base_reused 4` и одинаковые дельты (`de3325de…`: −90/107/107/107). Правка (обратимая, замерная):
optional `measurement_tag` joins тот payload — кейсы без него хэшируются как прежде (control: untagged key стабилен).

**Шум дельт не равен шуму ног.** На `word_sorting-0` при потолке 700 десять fresh пар дали joint-pass savings
113/119/132/146 → mean **128**, sd **13**, SE 6. Прежняя оценка pair σ ≈ 188 (из leg-sd 133) была не про эту
величину; resolvables эффекты порядка 30 токенов, а не 300.

**Контроль знака не дал ranking доз.** α=+20 (`2b71db5e`): savings −58…187, mean 72, sd 81 (SE 33); α=−20: mean
128, sd 13. Разница 56 при pooled SE ≈33 → ~1.7σ → дозы не различимы. Вердикты при +20: шесть tie.

**Потолок 700 делает вердикты кейса ненадёжными.** Смесь over десять пар: 1 win / 2 loss / 4 tie / 3 both_failed —
нога падает на обеих arms, значит скоринг тесен. Вывод: честный канал на дешёвом кейсе — paired token difference;
savings ~100 токенов из 700 — пара процентов, ниже приёмки.

**Эта цифра superseded: потолок был артефактом.** `word_sorting-0` никогда не превышал 982 completion-токенов (99
ног), а сегодняшний манифест нёс bench-limit **700** → обрезка ног. При потолке 8192 (`251c6002`, четыре fresh пары)
savings стали **−65 и −6** (кандидат тратит больше), вердикты 1 win / 1 loss / 2 tie. То есть знак «экономии» держался
на обрезке; надёжного эффекта нет ни в одну сторону. Инструменты: `tools/reasoning-spread.py`,
`tools/sorting-token-power.py`, `tools/make-sorting-power-manifest.py`, `tools/per-dose-savings.py`.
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
