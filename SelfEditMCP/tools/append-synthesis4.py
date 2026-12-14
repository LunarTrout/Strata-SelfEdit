from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 4: каналы нашего хибрида и что они исключают (2026-12-13)

Источник: Afendulev et al. «What Attention Recalls and Recurrence Controls» (2026.findings-emnlp.2061), Qwen3.5 и Falcon-H1; код github.com/kirillTerra/split-prefill.

**Интервенции:** split-prefill (оставить только KV ИЛИ только recurrent state) и state-swap (KV из одного контекста + state из другого в одном проходе). **Результат:** точный retrieval выживает только через attention (64–98% полной точности), recurrence даёт ноль; язык и persona — наоборот (recurrence 70–80% и 3–5×, KV-only ≈1%). State-swap показывает: значение берётся с KV-стороны.

**Для нашей модели это означает:** правки на GDN-слоях (L5, L13, L22, L37) физически не могут изменить factual/answer content — только стиль/persona/форму. Все наши flat/harm-исходы там были ожидаемы, а единичные «wins» — шум формата. Content-правки обязаны стоять на **full-attention** слоях; это и есть объяснение нашей нулевой серии.

**Проверка на нашей стороне** (дешёвая, до кандидатов): split-prefill-like ablation через движок — правка на attention-слое меняет answer-margin, правка на GDN-слое его не меняет. Если не меняется margin, кандидат не стоит прогонять.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))