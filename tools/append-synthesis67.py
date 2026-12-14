from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 67: композиты — не аномалия, а норма; interference задаёт модель (2026-12-13)

Источники: Subbiah et al. «On the Limits of Steering Vectors» (2607.01802): при одновременном применении двух векторов **trait expression падает ≥15% у всех методов** и появляется неcoherence; Samsung «Steering Interference Reflects the Model's Defaults» (2609.06951): что двигается при steering — определяется **моделью** (её defaults, chiefly refusal), а не направлениями правки; GEMS (2606.19946): геометрические constraints дают 98% против 92% baseline при трёх directions, interference тестируется через cos(H_L31, dir_i) и norm disruption; Orthogonal Parametrized Multi-Attribute Steering (2610.37517) и Interference-Aware Composition (2026.findings-emnlp.1024): ортогонализация как soft penalty/regularization; Multi-Attribute Targeted Intervention (2502.12446): single-attribute надёжен для language/jailbreak/conciseness, композиция — нет.

**Перенос:** наши AB-комозиты с harm — ожидаемое поведение класса, а не сигнал о неверных direction'ах. Правила: (a) один attribute на кандидатов, композиция только с ортогонализацией и явной проверкой interference через cos и KL; (b) ожидать падения ≥15% при наивном сложении; (c) измерять, какие defaults модели «релаксируются», а не только целевой атрибут.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))