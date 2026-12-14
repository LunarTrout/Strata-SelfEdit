from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 107: где на самом деле есть сигнал — retention-набор (2026-12-13)

`tools/stable-cases.py` считает **per-leg** passed (из `base_graders`/`candidate_graders`), а не парный вердикт. Итог: **81 кейс со стабильным base pass** — `retained` 101/124, `transition-a` 35/90, `word_sorting-0` 21/21, `regression-2048-move-copy-*` 13–20/20, `protected-control` 15/15; кейсов вообще без base pass всего **5** (`probe-1-r2`, `probe-1-r3`, `raven`, `river`, `state-step-59`).

**Следствие для пайплайна:** погоня за both_failed — путь без сигнала ( comparables = 0 ). Рабочий дизайн: **retention (не сломать стабильные pass) + стоимость токенов/шагов** на этом наборе, плюс extraction-нога для формата. Это измеримо за один короткий триал и даёт предсказуемый знак.

Проверенные итоги серии: `aa9be079` (baseline, 2 пары, fail/fail), `89ffe21f` (2 pairs both_failed, proof подтверждён, 46 s), `d55595cb` (3 пары, strict 0/3), `0603b673` (invalid, ветка исчерпана), **`4d2eb1fe`** (адаптер `06338c84…`, L27 scale 0.5: 3 пары, все both_failed, **proof на каждой candidate-ноге**, 179.8 s, 22279 токенов, budget_wall 0) → содержательный нулевой результат при подтверждённом применении; на `word_sorting-1` кандидат потерял gold из boxed (harm-сигнал).
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))