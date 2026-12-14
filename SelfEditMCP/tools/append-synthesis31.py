from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 31: что реально даёт выигрыш — direction и gate, а не тонкий выбор слоя (2026-12-13)

Источник: Nelwan & Wicaksono «Deployable Per-Instance Multi-Layer Activation Steering» (2608.08829), код github.com/pesolosep/per-instance-layer-steering; Llama-3-8B + Aya-Expanse-8B, Anthropic Persona, 700 instances/trait, 200 train, 100 holdout, 2400 evaluations, K∈{1..5}.

**Числа и выводы:**
1. **Greedy TKM почти равен exhaustive** (exhaustive не превосходит TKM более чем на 2.62 pp); Shapley attribution: первый ранг TKM — самый высоко-credit слой в 91–100% выборов → **тонкий совместный поиск слоёв почти не нужен**.
2. **Direction inference даёт больше, чем выбор слоя.** W2S-Multi восстанавливает 93% (Llama) / 66% (Aya) exhaustive lift; но **Routed** (те же фиксированные слои + direction classifier) **matches or beats** его в 19/24 конфигураций и выигрывает 0/12 Aya-конфигураций против W2S-Multi → большая часть deployable-выгоды от **знака/направления**, а не от слота.
3. **Простой предиктор достаточен:** logistic regression на PCA-фичах даёт ROC-AUC ≥0.949 (0.985/0.992, ECE<0.06), probe-based compass хуже (0.84–0.94 на Aya); NDCG@K 0.87–0.88 (2.9–4.8× random).
4. **Saturated inputs:** при baseline p≥0.99 правки не нужны; «much of the full-set advantage is avoided damage on saturated inputs» → наш measurable headroom существует только на **movable** кейсах; критерий должен фильтровать по baseline confidence, иначе мы меряем шум на уже решённых кейсах.
5. **Adaptive-K gate** сохраняет почти весь fixed-K=3 lift при меньшем числе слоёв и защищает от severe failures при высокой дозе.
6. **Held-out traits:** median 88% in-trait lift → перенос на новые цели реален, но с потерей.

**Что это меняет в нашем контракте:** приоритет = (a) отбор movable кейсов по baseline-уверенности, (b) знак/направление через дешёвый PCA-logistic предиктор, (c) K=2–3 слоя с gate, (d) один trial; слот-свип — низкий приоритет.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))