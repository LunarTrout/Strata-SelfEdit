from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 110: ПЕРВЫЙ подтверждённый win от pre-flight-калиброванной дозы (2026-12-13)

Адаптер **`c3b76930ba8983be87fe46a0`** (QSA `blk.27.attn_output.weight`, rank 1, negative знак, dose ratio 0.102 → band gentle, собран через `tools/scaled-proposal.py` + `tools/preflight.py`) прогнан в `quick_eval(bbeh-hard, 7 кейсов, xhigh)`: job `7cb76252dbcf494082b32e305fcc23b7`, **79.9 s**, `applied` = adapter id на строках (квитанция), итог **wins 2 / losses 0 / both_failed 5**, `verdict: promising`.

Выигрыши: `word_sorting-0` (candidate `'Final answer: 2'` = gold, base не прошёл при 700 токенах с пустым tail) и `web_of_lies-0` (candidate `'no, no, no'` = gold, 348 токенов против base 500 с обрезанным tail).

**Граница вывода:** это не promotion. Требуется (a) проверка, что base-ноги не были ограничены бюджетом/обрывом (base_tail пуст), (b) retention на 81 стабильных кейсах, (c) независимое семейство и повтор. Но метод «pre-flight → одна пара» дал первый измеримый сигнал там, где свипы давали только tie/harm.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))