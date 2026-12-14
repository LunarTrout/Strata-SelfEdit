from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 7: рецепт identification head-circuits без градиентов (2026-12-13)

Источник: «Spectral Probe-Circuits» (2605.24059), код github.com/skydancerosel/spectral-probe-circuits; валидация 51M–1B-active/7B-total, dense и MoE.

**Три шага:**
1. **Spectral indicator** — находит heads, делающие sustained content-dependent computation, без labels/attribution gradients (PR-integral).
2. **Task-pattern screen** — меряет attention от task-relevant query position к canonical target positions; это делает индикатор task-specific и даёт candidate circuit.
3. **Causal verification** — group-ablate candidate против **matched-random control в тех же слоях** плюс all-heads-in-layer upper bound.

**Почему это важно для нас:** наши провалы «какая правка работает» — это шаг 2–3, но сделанный на **verdict grids**, а не на attention-паттернах; у нас нет ни spectral-индикатора, ни matched-random ablation, ни upper bound. Рецепт даёт дешёвый путь: измерить, где commitment (query position → aggregator), затем групповое вмешательство с контрольными head'ами того же размера и того же слоя.

**Ограничение:** upper bound показывает, сколько вообще доступно в слое; если оно мало, любой rank-1 там бесполезен — это аналог LAP-фильтра для head-level решений.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))