from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 19: равная норма ≠ равное вмешательство; controls как распределение (2026-12-13)

Источники: «Match steering interventions by output-distribution shift, not input vector norm» (theaiarchs pattern-KL); Raj «How Far Can You Steer?» (2611.06001, specificity controls: 20 norm-matched isotropic + 20 label-shuffled directions per operating point, random directions calibrated to CAA off-target KL на 48 validation prompts); Mashayekhi et al. «Stress-Testing Random-Vector Controls» (GPT-2-XL ActAdd, 57 prompts, max abs error 1.74e−6; при coefficient 10 **9 из 20** свежих random-realizations дают больший mean normalized KL); Aluguvelly exact-value audit (35 structured controls: permuted entropy weights, per-pack sign flips, leave-pack-out rebuilds, random inside source subspace); TIKE top-k truncated KL estimator (2026.acl-long.405).

1. **Доза = shift распределения, не норма.** Fisher-кривизна вдоль направления различается на порядки → наши norm-matched α-сравнения confound «сколько сдвинули» и «как выровнено». Правило: matching по **output-distribution shift** (KL), а не по норме.
2. **Одна random-realization недостаточна.** Разброс control'ов значителен (9/20 превышают) → нужен **распределение controls**, и заявлять эффект относительно его квантилей, а не одного запуска. Это объясняет наши «win» без significance.
3. **Дешёвый KL у нас доступен:** top-k truncated estimator работает по логитам первых k токенов → наш `answer_margin` (logits по letters) даёт приближённый KL без полного прогона; используем как guard (порог SteeringControl: discard при >10%).
4. **Structured controls сильнее isotropic.** Per-pack sign flips / leave-pack-out rebuilds сохраняют структуру данных → добавляем их к нашим control-наборам (у нас есть пары trials → label-shuffled варианты).

**Контракт обновлён:** route_select → агрегированный DiM → dose по KL-shift (не норме) → effects относительно распределения controls → один trial с retention.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))