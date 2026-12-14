"""Append state-channel noise bounds to the experience document (idempotent).

Usage:  python tools/append-state-noise.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Noise state-канала: повтор одного адаптера (0.147) больше, чем смена дозы (0.122)"

SECTION = f"""{MARKER}

| сравнение capture'ов (позиция 194, дословный `regression-2048-move`) | before relative | input relative |
|---|---|---|
| +20 (`c50c90fe`) vs +8 (`96e02e7c`) | 0.122 | 0.065 |
| **+20 vs +20 (тот же адаптер)** | **0.147** | 0.071 |

Значит на этом слое состояния между прогонми различаются сильнее, чем из-за дозы → alignment-цифры
(0.006–0.042) годятся только как порядок величины; выбор directions требует усреднения нескольких captures или
probe-батчей (`probe_activations` усредняет mean по промптам). Это третья независимая оценка недетерминизма
после logit-шума (5.40/6.08 max|Δ| при vocab 248320) и paired-дельт (sd 13 при surface sd 10205).

Инструменты: `tools/compare-captures.py`, `tools/capture-displacement.py`; журналы `55829564…`, `bd04ac93…`.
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
