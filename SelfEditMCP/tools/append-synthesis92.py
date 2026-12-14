from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 92: format-compliance как управляемый класс (2026-12-13)

Источники: «Improving Instruction-Following through Activation Steering» (2410.12877): CAA на слоях 14–17 Olmo3-7B-IT, **positive μ увеличивает compliance rate и масштабируется с μ**, успешно переопределяя естественную индукцию (abductive inclination) на αNLI; Deco-G (2510.03595, 2026.acl-long.764): FEM-оценка compliance как likelihood в posterior `P ∝ P_LM · P_FEM^γ`, γ по умолчанию 1 → decoupling format от solving; In-Writing (2601.07525); format bias (NAACL 2025, 2408.08656): 7 методов wrapping и систематическая оценка на MMLU/BBH/GSM8K/FairytaleQA/HotpotQA; Verifiable Format Control (2502.04498).

**Наш статус:** у нас format-класс уже измерен дешёво — prompt cue даёт `\boxed{}` во всех трёх diagnostic-кейсах (boxed match gold True), токены +86%/+42%/+34%; steer-подход требует hidden states (недоступны дёшево), поэтому **prompt cue — рабочий измеритель**, а не адаптер. Вывод: форматный класс закрывается без весовых правок; наши weight-кандидаты должны целиться в содержательные 87% провалов.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))