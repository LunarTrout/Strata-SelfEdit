from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 127: форк не дал supervision — контраст требует адаптера-изиляции (2026-12-13)

`67fe3965f9b989157ad49722` прочитан: все три ветви (`obs`, `inter`, `ctrl`) **fail** (3093/3632/3092 completion токенов, prompt 4500/12139/4500, 134.9 s, 30956 токенов, budget_wall 0) → passing control отсутствует, контрастная пара не возникла. Проверка готовности: `tools/check-contrast-readiness.py` → для `00140783…` и `67fe3965…` `ValueError: Require a clean baseline contrast`.

**Вывод о методе:** captures (`paired_states.collect`) требуют триала, где адаптер даёт изолированный результат (reproducible fail + passing control), а не простого форка архивного префикса; единственный пул с win-сигналом — `1121f762396e8a28460b0e58` (α=−8, 4 wins / 2 losses). Следующий шаг: кандидат-пара на кейсах с известным base pass при текущем рантайме → mine → collect → bank.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))