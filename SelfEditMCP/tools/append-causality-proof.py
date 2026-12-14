"""Append the application-verification result to the experience document (idempotent).

Usage:  python tools/append-causality-proof.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Causality проверена: adapter_proof несут все candidate ноги, base — off"

SECTION = f"""{MARKER}

`verify-adapter-application.py` по per-leg файлам: в трёх +20 batch'ах на orientation-кейсе **16/16** candidate
ног несут dose identifier и **16/16** base отчитываются `off`; в ordering-репликации 6/6 similarly. Значит потери
attributed весам правки, а не misconfiguration запуска.

Грабли: `adapter_proof` лежит в per-leg файлах (`<case>.candidate.json`), а не в nested legs `pairs.partial.json`
→ первая версия проверки дала ноль proof'ов и была исправлена. Инструмент: `tools/verify-adapter-application.py`.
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
