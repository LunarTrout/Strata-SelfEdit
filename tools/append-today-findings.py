"""Append today's measured facts to the experience document, refusing to write twice.

Usage:  python tools/append-today-findings.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Итоги сегодняшних замеров (после подмены чекпойнта)"

ADDENDUM = MARKER + """

- **Reasoning-поле следит за бюджетом, не за стратегией.** `boolean_expressions-0`: 35 readings дают 6161 в 34; единственное 3089 — ноги с completion 3870/4096 (обрезка потолком). Base и candidate при новом рантайме совпадают, старый рантайм тоже → ранг-правки не меняют длину thinking, и тезис «новый чекпойнт меньше overthink'ит» на этом кейсе не подтверждён.
- **Граница портировки.** Из «portable 39» шестнадцать блокируются пакетами (`rdflib`, `sklearn`, `cv2`+`shapely`, torch-семья), ещё несколько требуют компилятора (gcc/clang/make/cargo/rustc/java/ffmpeg/Rscript отсутствуют) или сервиса из docker-compose (`simple-sheets-put`). Реально исполним новый кейс — `rare-mineral-allocation`; `bn-fit-modify` lacks свой датасет и R, поэтому его reading следует читать как invalid, а не fail.
- **Счётчики поверхностей сегодня.** `boolean_expressions-0` 7 pass / 0 fail; `word_sorting-0` 5 pass / 0 fail; `regression-2048-move-ws` 6 pass / 0 fail с двумя непересекающимися полосами цены (0 identical-перезаписей → 6019/8775/9469; ≥5 → 24618/30627/37915). Правки драйвера (tool-over-final, no-op hint, b64) поверхности не сломали.
- **Давление харнесса работает выборочно.** `rare-mineral`: HINT-fired 4× и `solution.txt` появился (objective 1998.34 против референса 1987.85, +0.53%, но gradient norm 294.18 против <1e-4). Это единственный случай за сессию, где называние артефакта дало файл.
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
