"""Append the frontier half of 'what passes today' to the experience document.

Kept as a script rather than inline because PowerShell 5.1 mangles multi-line python -c and the bash tool has
no WSL distribution here.

Usage:  python tools/append-frontier-surface.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"

MARKER = "## Что проходит сегодня — фронтир-часть"

ADDENDUM = MARKER + """

| кейс | чтения | потолок/шаги | артефакты ног |
|---|---|---|---|
| `regression-2048-move-ws` | **3 pass / 0 fail** | 40000 / 20 | completion **9469, 24618, 37915** — четырёхкратный разброс цены при одинаковом правильном ответе; 8–16 шагов |
| `tb-huarong-dao` | 1 pass / 3 fail | 24000–32000 / 16 | 7670 pass; 12321 fail; invalid из обрезки на 11 токенов у потолка; 26393 clean fail с двумя одинаковыми перезаписями `solver.py` (3785) |
| `tb-relu-extraction` | 0 pass / 3 fail | 24000–60000 | 48000×2 (истощение), 32200 при 12 шагах, **40240 при 24 шагах** — 12 записей, 8 shell, `stolen_A1.npy` нет |
| `tb-dna-assembly` | 0 pass / 2 fail | 24000 | 5882; **19307 при 24 шагах** — `analyze.py`, `inspect.py`, `analysis.txt`, `summary.txt`; `primers.fasta` нет; 5 шагов «unknown tool None» |
| `tb-regex-log` | 0 pass | 48000 | упёрся в потолок дважды |

Два факта держат список честным. (1) При ослабленных ограничениях (24 шага, потолок выше израсходованного) оба «неспособных» кейса продолжают исследовать и не коммитят — бюджет, шаги и дефект парсинга исключены. (2) Единственный выживший кейс стоит на трёх прохождениях, а его цена различается вчетверо, поэтому одиночное reading здесь ничего не доказывает.
"""


def main() -> int:
    text = DOC.read_text(encoding="utf-8")
    if MARKER in text:
        print(f"already present; not appending twice ({len(text.splitlines())} lines)")
        return 0
    DOC.write_text(text.rstrip() + "\n\n" + ADDENDUM + "\n", encoding="utf-8")
    after = DOC.read_text(encoding="utf-8")
    print(f"appended; lines now {len(after.splitlines())}, marker count {after.count(MARKER)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
