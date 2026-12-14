from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 47: предиктивный критерий слоя и цена direction (ToA-Steer appendix) (2026-12-13)

1. **Слой выбирается по relative depth, не свипом.** Logit lens на prompt-end токене: |logit(tool) − logit(skip)| ~0 в ранних слоях, резко растёт на ℓ∈[20,28], пик **ℓ=26** (Qwen3-8B); per-sample oracle подтверждает; **пик на 0.71–0.72 L во всех четырёх моделях** → для нашей 40-слойной модели это **≈28**, т.е. наши QSA слоты **27 и 31** — прямой предиктивный критерий вместо 100-попыточного свипа.
2. **N=50 контрастных пар достаточно:** accuracy резко растёт с N=5 до 50 и плато на всех бенчах; fitting direction = **100 forward passes, без градиентов** —far дешевле SFT/GRPO. Это наш рецепт построения direction.
3. **Routing:** K различается по бенчам (2 на MATH → 5 на GPQA);.instances с одинаковым оптимальным m образуют связные кластеры в PCA-2D; **random direction / random clusters / removal of routing стоят 4.9–13.2 pp**, тогда как fixed K или imbalance ≤1.8 pp → routing necessity больше, чем точность K.
4. **Decision-point vs toàn trajectory:** steering только до первого действия восстанавливает **62–65%** полного выигрыша и beating static-best на всех четырёх моделях → выигрыш主要来自 decision, а не扰动 всей генерации.
5. **Soft > hard routing:** linear hard router падает на 3.5 pp ниже static-best (каждая misclassification пушит не туда) → использовать magnitude selection по held-out accuracy, не бинарный класс.

**Наш конкретный план поколения:** слот 27 (0.71·40), N=50 пар из реальных выводов trials, direction = DiM/PCA-первый компонент, K∈{2..5} кластеров по decision-token activations, magnitudes по held-out accuracy, guard ρ/KL против off-manifold (|m|~150 collapse у них), baseline'ы prompt/static/diversity+verifier.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))