from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 58: инструментальная граница — scan_layers не даёт данных на resident engine (2026-12-13)

Факты: `scan_layers` с реальным adapter_id `01661e0f…`, 20 токенах из `trials/projection/009e269d…/prompt.tokens`, position 18 → вернул 2 run_id (`b6c8bce4…`, `b435ec57…`), но через 25 s: **output-каталог отсутствует, log = 0 байт**. Это третий повтор того же класса сбоя (ранее `910309de…`, `c6620765…`). Валидационные требования инструмента: `tokens` массив обязателен (`tokens_file` неизвестен), position должен быть zero-based **до последнего** токена, adapter_id должен быть существующим SelfEdit-адаптером (metadata only).

**Следствие:** измерительный путь «cheap per-layer scan» на resident engine **недоступен**; E5 graded response и κ/ρ замеры через движок невозможны без перезапуска lease-сервера на другом слое (внешнее действие) или без alternative instrument'а.

**Альтернативы в той же цели (без нарушения критериев):**
1. Trial-based paired measurement: `submit_trial` с двумя ногами (candidate + control) на both_failed инвентаре, метрика cost-per-correct/paired margin из `usage` — данные уже извлекаются скриптами.
2. `answer_margin` как base-only прокси (проверено: требует tokens массив; letters для не-MCQ бессмысленны → использовать только на MCQ-кейсах).
3. Offline analytik: κ-floor и ρ по существующим 2503 capture-парам (уже сделано, часть 57) — не требует движка.

**Правило:** не объявлять «нет эффекта» на основании отсутствия данных; классифицировать как INCONCLUSIVE с указанием инструмента.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))