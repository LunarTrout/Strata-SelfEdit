from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 22: наши детерминированные ошибки — это self-consistent errors (2026-12-13)

Источники: Tan et al. «Too Consistent to Detect» (2025.emnlp-main.238); «Agreement Is Not Truth» (2026.emnlp-main.631); DECK taxonomy (2606.02289); Liu et al. Fractional Reasoning via Latent Steering Vectors (2506.15882); Egbuna ALS (2509.18116).

1. **Классификация нашей находки.** `arc-0c9aba6e` и обе провальные ноги записали одну и ту же неверную сетку — это ровно **self-consistent error**: mainstream detection (self-consistency, samplers) его не ловит; CBW rates зависят от задачи, а не генератора; на StrategyQA ≥15% ответов ошибочны при 90% agreement → никаких выводов из «модель уверена» делать нельзя.
2. **DECK 2×2** (consistency × confidence) даёт язык для наших дефектов: мы должны метить каждый класс как CE/IE по обеим осям и выбирать метод детекции под сигнатуру, а не один universal scorer.
3. **Fractional Reasoning / ALS:** latent steering даёт непрерывный контроль intensity без обучения и дешевле test-time optimization (ALS амортизирует оптимизацию) → это прямой baseline для нашей «экономии токенов»; любой compression-кандидат должен beating этот baseline при равной точности.
4. **Следствие для our trials:** правки не могут «исправить» self-consistent ошибки статистикой выборки; нужно либо механистическое вмешательство в commit-путь (late attention), либо external verifier/UQ-gate.

**Итог:** в журнал добавляется ось DECK-классификации дефектов; compression-кандидаты сравниваются против Fractional Reasoning/ALS-style baseline, а не против bare.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))