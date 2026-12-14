from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 87: извлекаемость ответа — самый дешёвый рычаг (+7–9 pp) (2026-12-13)

Источники: AOT Library «Make the final answer reliably extractable»: instructed `\\boxed{}` даёт **93.9%** там, где pattern-matching по free text даёт **20.8%**; answer-first JSON ронял GPT-4o с **95.60% до 55.34%**; **девяти-токенный answer cue поднимал две малые thinking-модели на +8.0 и +7.0 pp**; правило «force an answer at the limit and label it forced». Deco-G (2510.03595) decouples format adherence от problem solving; In-Writing (2601.07525) — свободное reasoning затем структура; Suffix-Constrained Greedy (2603.01243); Budget Forcing; Format Tax (2604.03616): доминирующая стоимость входит на уровне prompt; LLMs Are Biased Towards Output Formats (2408.08656); Emperor's New Reasoning (format imitation overshadows understanding).

**Почему это наш главный рычаг:** 71 из 171 non-pass ног — «нет извлекаемого ответа», а dual-грейдер показал форматные обёртки. Значит **prompt-level answer cue** (девять токенов, `\\boxed{}`-стиль) может дать +7–9 pp без адаптеров и весов — это обязательный baseline, который должен beating'аться любым кандидатом, иначе «улучшение» будет просто извлекаемостью.

**Правило честности:** если мы добавляем cue в промпт, это **не** improvement адаптера, а измерительныйbaseline; вердикты кандидатов надо сообщать Both ways (с cue и без), и promotion по-прежнему требует absence of proof + retention.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))