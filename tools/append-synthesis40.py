from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 40: где boost работает, а где потолок весов (2026-12-13)

Источники: Snell et al. breakdown (theorempath): easy prompts — sequential revision > parallel sampling; harder — mix of parallel+sequential > любой экстремум; medium — beam search > best-of-N; **на самом трудном五分е промптов ни один метод не даёт прироста**; «When More Thinking Hurts» (2026.findings-acl.1199) — marginal utility thinking убывает и может вредить; Balachandran et al. (2504.00294) — benefits/limits across 9 models, 8 tasks; Alomrani survey (2507.02076) — adaptive/budget control; Ettahali TGAS — steering pruned model when to stop через branch-point continuation labeling (activated groups subtracted).

**Перенос на нас:**
1. Наш класс трудных ARC-кейсов попадает в «hardest fifth» → **инференс-масштабирование и boost там имеют маленький потолок**; поэтому ожидание «+10 pp на самых трудных» нереалистично, реалистично +1…3 pp на medium/hard-mix и экономия токенов.
2. На medium-сложности **beam/mix > BoN** → если мы хотим measurable gain без правок, надо использовать mix-стратегию при равном бюджете как baseline.
3. Overthinking: больше thinking ≠ лучше; наш cap 12000 уже в зоне diminishing returns → compression/step-boundary steering (ReflCtrl −43%) более有理но, чем増 бюджета.
4. TGAS-рецепт даёт способ строить direction из **branch-point continuation labeling** (закрыл бюджет vs не закрыл) → это наш аналог «петля vs остановка» и источник direction для suppression.

**Итог:** приоритет boost-класса — medium/hard-mix кейсы с measurable margin/cost метриками; hardest fifth заявляется как потолок весов, не как цель адаптера.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))