from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 97: локализация ≠ steerability подтверждено на 6 моделях (2026-12-13)

Источники: Agarwal et al. «Localization Does Not Imply Steerability» (2611.07478): characteristic failure — модель пишет один неверный sign token посреди вычисления, остальная арифметика верна; per-layer readout показывает, что неверный sign коммитится **late, MLP-слоями**, на шести открытых моделях 14B–675B; NumeroLogic (2404.00459): number encoding даёт **rectification >80%** ошибок вычитания и +1–6% на non-saturated tasks при 99.6–99.86% baseline; instruction-following steering (ICLR 2025): boost только для 2 из 4 моделей при 60–90% baseline; Dynamic Activation Composition (2406.17563); episodic memory steering (2025.findings-acl.706).

**Значение для нас:** (a) подтверждение, что найдённый слой/канал **не гарантирует** steerability — наш свип по «readable» слоям обречён; (b) класс «один неверный знак/порядок» коммитится late в MLP → у нас нет доступа к MLP → weight-путь для этого класса закрыт, нужен либо prompt/decoding remedy (NumeroLogic-style encoding), либо измерение без правок; (c)我们的 содержательные провалы (word_sorting ordering, web_of_lies) могут быть именно этим классом → стоит проверить offline: есть ли в трейсах «почти верно, одна ошибка».
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))