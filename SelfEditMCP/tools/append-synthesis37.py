from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 37: мощность — почему наши вердикты физически не могут показать +2–3 pp (2026-12-13)

Источники: NVIDIA NeMo Evaluator compare; DASS eval-sample-size; Evan Miller (via MOEModels/VidyalAI); Reinforced Labs; llm-power; «Resolution Diagnostics for Paired LLM Evaluation» (2605.30315).

**Числа:** power зависит от **discordant pairs**, а не от общего n: 10 discordant → MDE ~28%; 50 → ~12.5%; 100 → ~8.8%; 500 → ~3.9%; 1000 → ~2.8%. Для 3-пп gap при 10% disagreement нужно **~870 items**; Miller: 969 вопросов для 3 pp при 80% power, рекомендация ≥1000 для нового eval; paired сравнение сжимает error bar на 20–36%.

**Что это значит для нас:** наши пакеты по 4–7 кейсов дают MDE ≫ 3 pp → «tie» почти гарантирован, а «win» — случайность. Выводы:
1. Бинарные вердикты — **плохой** measurable для boost-класса; нужен **непрерывный парный сигнал**: `d_i = margin_candidate − margin_base` (у нас `answer_margin`) и cost-per-correct; n=20–50 paired наблюдений даёт MDE вreasonable единицах.
2. Вердикт-trial остаётся только для **defect-class** проверок (где эффект должен быть качественным: fail→pass), а не для 2–3 pp.
3. Отчёт обязан печатать MDE runs'а (практика Nous/Reinforced), чтобы «no significant change» читалось против того, что run мог detectar.

**Итог:** переопределяем primary metric boost-класса на paired margin/cost-per-correct с заявленным MDE; вердикты — secondary.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))