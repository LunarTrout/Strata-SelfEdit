"""Append the literature derived plan to the experience document (idempotent).

Usage:  python tools/append-research-plan.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Ресёрч-план: что говорят статьи и чем наш канал отличается"

SECTION = f"""{MARKER}

| источник | что делает | почему важно для нас |
|---|---|---|
| Højer/Jarvis/Heinrich, ICLR 2025 | control vector из **residual stream**, применяется как `cℓ·α`; улучшения bAbI/GSM8K, transfer между задачами, знак зависит от задачи | мы правим **вес** `attn_output` ранг-1 — другая параметризация |
| Fang et al., ACL 2026 (SAE-Steering) | SAE разбирает entangled hidden states; отбор фич по **поведенческому контролю** на validation (judge), +15% к control effectiveness, **+7% absolute accuracy** при исправлении ошибочных paths | направление надо выбирать по измеренному контролю, а не по norms contrast'а |
| ATLAS (arXiv 2601.03093) | verifier-guided adaptive steering; пик около **α≈1.0** в их шкале, 1.25 даёт короткие генерации |我们的 ±20 гейт — совсем другая масштабная сетка |

Практические следствия для SelfEdit-канала: (1) цели — конкретные стратегии наших дефектов (completeness/verification
для incomplete answer set, backtracking для mirrored board), а не generic «solved minus failed»; (2) отбор direction'а
по поведенческому контролю на validation-кейсах (`route_select`/paired-ноги), а не по одному contrast'у; (3) ждать
эффекта от magnitudes больше ~1 в чужой шкале не стоит — our rank-1 weight edit уже даёт harm при cap.
Источники: aclanthology 2026.acl-long.974, arxiv 2601.03595v2, proceedings.iclr.cc (2025 rep-engineering).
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
