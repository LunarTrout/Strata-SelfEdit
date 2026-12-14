from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 26: предиктор steerability до full rollout (ASTEER/SteerBoost) (2026-12-13)

Источник: Fan, Cheng, Li, Feizi, Zhou «When is Your LLM Steerable?» (2606.11599), код github.com/Fcr09/SteerBoost.

**Факты:** testbed ASTEER — **1.4M steered generations, 150 concepts**, каждый прогон размечен success/failure; признаки извлекаются из скрытых состояний **до и после** steering по слоям и первым шагам декодирования; GBDT предсказывает **under-steer / success / over-steer** без полного rollout; **~0.7 macro-F1 на unseen концептах**; три группы признаков (Geometry, Decoding Dynamics, Steering Condition) комплементарны: ALL лучший в 5/6 ID-settings и топ-2 в 11/12, а **Geometry alone лучше/не хуже на OOD** (4/6) → приоритет геометрии при переносе; предиктор используется как guidance для поиска силы со значительной экономией декодирования.

**Что это даёт нам (прямой ответ на «понимать заранее»):**
1. Наш аналог: признаки = (a) Geometry — cos/gain между direction и активациями на слоте (у нас `route_select`), (b) Decoding Dynamics — как margin меняется по первым токенам (`answer_margin`), (c) Steering Condition — доза в ρ/KL-единицах и KL-shift.
2. Разметка: из архива trials у нас уже есть исход (win/tie/loss/both_failed) → можно собрать собственный классификатор «under/ok/over» на **наших** прогонах и использовать его для отбора кандидатов до полного trial.
3. Ожидаемая достижимая точность предиктора ~0.7 macro-F1 — не 1.0, значит он **фильтрует**, а не гарантирует; это совпадает с нашим правилом «formal win = отсутствие доказательства».

**Связка:** предиктор заменяет свип вердиктов第一阶段; второй этап остаётся один полный trial с retention/cost-per-correct.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))