from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 93: truncation не наш основной класс — измерено (2026-12-13)

Скрипт `tools/truncation-vs-noanswer.py` по всем ногам архива: **budget_wall редки** — loss 11, win 9, both_failed 3, budget_wall 5; эвристическая «обрезка» (контент не заканчивается знаком) даёт fail 156 и tie 530, что слишком широко и не доказывает truncation.

**Сопоставление с literature:** `abuahmad369/reasoning-termination` — 120 попыток при 32k: 95 остановились сами и почти все correct; **25 упёрлись в ceiling посреди вычисления и получили 0, «because there was no boxed answer on the page»** → их разрыв 91.4 vs измеренное — это извлекаемость, а не reasoning. ROM (2603.22016) backtraces к well-formed boundary и добавляет фиксированный cue; «</think> doesn't stop reasoning» (2026.emnlp-main.2065) — spurious termination; Word Salad Chopper (2511.00536); ThoughtTerminator (2504.13367).

**Вывод:** у нас класс «нет ответа» (71 нога) больше связан с формулировкой/структурой вывода, чем с budget wall; значит remedy — cue/reserved last step (prompt-level), а не weight-правка; weight-класс должен целиться в 87% содержательных провалов.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))