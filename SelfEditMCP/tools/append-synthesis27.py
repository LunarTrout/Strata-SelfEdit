from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 27: предсказание side-effects до вмешательства (2026-12-13)

Источник: Duan «Pre-Intervention Prediction of SAE Steering Side Effects» (2606.08365).

**Факты:** side effects операционализируются по двум осям модульности — **effect stability** и **collateral spread**; признаки **decoder geometry, activation statistics, co-activation structure, direct-logit footprint** предсказывают лучше, чем frequency-only и magnitude baselines; сигнал сильнее на GPT-2-small/Pythia-70M/Llama-3.1-8B (выживает residualization против magnitude-confounds), слабее на Gemma-2-2B; held-out screening показывает, что ранжирование unseen фичей по predicted cleanliness даёт более чистые steering на свежих контекстах, но **успешная ось различается по модели** (GPT-2 — cleanest, Pythia — stability, Llama — collateral, Gemma — частично); при расширении словаря 32K→128K сигнал сохраняется, payoff менее стабилен.

**Перенос на нас:**
1. Наш дефицит — **collateral-KL** в критериях; этот источник даёт способ предсказать его заранее из геометрии (cos/gain/co-activation), а не измерять постфактум на вердиктах.
2. Признаки, которые у нас уже есть: cos/gain per slot (`route_select`), изменение margin по первым токенам (`answer_margin`), доза в ρ/KL-единицах; добавляется co-activation структура между слотами (можно мерить через captures).
3. Ограничение честности: ось успеха модельно-зависима → наш предиктор надо валидировать на **других** кейсах/целях (transfer), а не на тех же.

**Итог:** трёхступенчатый предиктивный контракт: geometry-признаки → предсказание stability/collateral → отбор;top-1 кандидат идёт в один полный trial.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))