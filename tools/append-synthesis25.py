from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 25: метрики класса «равная точность, меньший бюджет» (2026-12-13)

Источники: Erol et al. Cost-of-Pass (2504.13359): `R_m(p)` вероятность правильного ответа и `C_m(p)` ожидаемая стоимость → экономическая рамка; OckBench (2511.05722) — efficiency metric = Output Tokens включая reasoning при greedy decoding; CAID (2026.findings-acl.1942) — reference-free оценка полезности шага (redundancy, relevance, density, contextual progress); Dual-Density (2512.15358) — compression-based плотность `D(s) = 1 − |C(s)|/|s|`; SmartThinker (2026.findings-emnlp.640) — step-level token allocation.

**Что это значит для нас:**
1. Наш главный observable должен быть **cost-per-correct** (стоимость одного правильного ответа), а не «win/tie» на вердиктах: он объединяет точность и бюджет в одну величину и не требует новых оракулов — считаем из `usage.completion_tokens` и вердиктов существующих прогонов.
2. Плотность шагов измерима **без референса** (CAID) или через сжатие (Dual-Density) → можно ранжировать наши трейсы по эффективности и выбирать dense-якорь для контрастных пар (связь с DenseSteer).
3. Greedy decoding + full output tokens = стандарт OckBench → наши прогоны уже совместимы, если фиксировать режим.

**Практический шаг:** посчитать cost-per-correct по архиву trials как baseline, затем сравнивать кандидатов именно в этой метрике (retention остаётся отдельной ногой).
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))