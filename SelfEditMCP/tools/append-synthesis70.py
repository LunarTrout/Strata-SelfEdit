from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 70: movability-фильтр практически доступен (2026-12-13)

Проверено: `tools/mk_tokens.py bbeh-hard web_of_lies-1 --force "The answer is ("` даёт **749 токенов** и корректный tail (`<|im_start|>assistant\n<think>\nThe answer is (`); letters id'ы: 'A'=32, ' A'=357, '(A'=4205, 'B'=33, ' B'=417. `answer_margin` принимает **массив** токенов (файл с ids через пробел не парсится — требуется comma-separated или массив), возвращает letter_logits и margin за один prefill (пример: 2 токена → margin 0.358; другой набор → margin 4.72).

**Значение:** movability-фильтр (part 31/38) можно строить офлайн-дешёво: токенизировать bench-кейс через локальный tokenizer pack, снять margin на answer-position, отбросить saturated кейсы (высокий margin), работать только на movable. Это не требует генераций и не нарушает оракулы.

**Ограничение:** margin — categorical proxy (часть 69), поэтому используется только для фильтрации и знака E5-кривой, не для количественных выводов.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))