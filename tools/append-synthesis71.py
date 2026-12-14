from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 71: подтверждение инструмента на реальных bench-кейсах (2026-12-13)

Сгенерированы токены с force `"The answer is ("`: `web_of_lies-1` (749 токенов), `word_sorting-1`, `time_arithmetic-1` (tail декодируется корректно: `...Use the date format in the question to answer the question.<|im_end|>\n<|im_start|>assistant\n<think>\nThe answer is (`); `boolean_expressions-1` отсутствует в `bench/bbeh-hard.json` (проверено оракулом Suite, неour ошибкой).

`answer_margin` принимает массив ids; проверочные прогоны: 2 токена → margin 0.358 (top A); 11 токенов → margin 1.553 (top B). Полный movability-профиль (margin на каждом bench-кейсе с вердиктами архива) — следующий шаг: он даёт фильтр saturated/movable без генераций и сверяется с вердиктами как categorical proxy (часть 69).

**Правило:** не использовать margin для количественных выводов; только фильтрация и знак E5-кривой.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))