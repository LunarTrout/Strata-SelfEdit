from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 21: адаптивная доза вместо фиксированной (2026-12-13)

Источники: STU-PID (2506.18831); «Steering LLM Thinking with Budget Guidance» (2026.findings-acl.1866); ACTS (2026.findings-emnlp.735); SelfBudgeter; EAST (2406.00244).

1. **STU-PID:** статический vector (SEAL) подавляет冗余 одинаково независимо от того, насколько chunk реально избыточен; PID-контроллер по lightweight chunk-level redundancy модулирует силу → **адаптивная доза** снимает нашу проблему «одна доза на все кейсы» и объясняет, почему фиксированный α даёт amplifier на одних cells и attenuator на других.
2. **Budget guidance / ACTS / SelfBudgeter:** управление длиной reasoning без изменения весов (prompt-level MDP controller, self-estimated budget, control tokens) — это альтернативная ветка для нашей «экономии при равной точности», доступная **без адаптеров**; полезна как baseline, против которого надо мерить любой steering-выигрыш.
3. **EAST:** entropy действий 0.1 → 0.65 при β=2 с сохранением >90% valid-ответов (Mixtral-8x7B); ограничение — тестировано на bandits, не на сложных sequential tasks. Значит entropic steering — управляемый рычаг для агентских петель, но не для content.

**Практический вывод:** наш кандидат должен нести **rule для дозы** (redundancy/entropy feedback) или явно фиксировать ρ и мерить KL-shift; сравнение всегда против prompt-level budget baselines, иначе «win» может быть просто меньшим числом токенов.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))