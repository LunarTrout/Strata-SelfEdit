from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 119: прогноз builder'а опровергнут поведением — layer 35 вредит retention (2026-12-13)

`quick_eval(bbeh23, 5 кейсов)` для кандидата `cc691995e5f68fd5f7c95610` (layer 35, rank 1, LOO 0.99605 против control 0.99785): job `a12ca4ebb…`, 289.7 s → **wins 0 / losses 2 / ties 1 / both_failed 2, verdict reject** (early_stop_losses). Конкретный harm на passing legs: `boolean_expressions-0` base pass '(A)' → candidate 'C'; `disambiguation_qa-0` base pass '(F)' → candidate '(C)'. `boardgame_qa-0` tie при удвоении стоимости (3868 → 5926 токенов).

**Вывод о методе:** преимущество LOO над norm-matched контролем в 0.0018 — **ниже уровня шума** и не предсказывает поведение; правка ломает retention. Значит нужно (a) требовать LOO-превосходство远超 шума (например ≥5% или повторные fold-seed), (b) добавлять штраф за смещение на success-состояниях, (c) не выбирать слой по этому признаку без подтверждения на passing control.

Сверка прогноза с исходом зафиксирована: «единственный layer beating control» → фактически reject; метод исправляется, а не переобъявляется.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))