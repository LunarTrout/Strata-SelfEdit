from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 44: ARC-класс — diversity+verifier даёт +16.5 pp без обучения (2026-12-13)

Источники: Hyun et al. «Diverse Inference for Solving ARC at a Human Level» (openreview 295UNarKmq): агрегация нескольких моделей/методов при test time с automatic code verification → **53% → 69.5%** на validation из 400 ARC-задач; Franzen et al. Product of Experts with LLMs (ICML 2025) — task-specific augmentations в training/generation/scoring + DFS over diverse high-probability candidates, LLM как generator и scorer; ARC Prize 2025 report (2601.10904) — top-3 команды используют test-time training и ensembles (NVARC 24.03%, ARChitects 16.53%, MindsAI 12.64%); «Don't throw the baby out with the bathwater» (2506.14276) — deep learning + program synthesis; TTT for abstract reasoning (2411.07279).

**Выводы для нас:**
1. В нашем классе (ARC-подобные задачи) главный рычаг — **разнообразие кандидатов + строгий верификатор**, а не единичный greedy прогон: literature показывает +16.5 pp без обучения.
2. Наш контракт уже позволяет несколько ног с разными sampling-конфигурацияmia и `exact_answer`/`workspace_tests` верификаторами → мы можем измерить diversity+verifier эффект **сразу**, без адаптеров; это обязательная baseline-нога.
3. Adapter-кандидат должен добавлять то, чего diversity не даёт: строгость верификации (strictness direction), предотвращение переписывания правильного ответа, экономия токенов при равной точности.

**Итог:** порядок поколений: (1) diversity+verifier baseline на 4–7 кейсах; (2) sampling-нога (LED-подобный sweep); (3) adapter-кандидат против обоих baseline'ов в метрике cost-per-correct и paired margin.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))