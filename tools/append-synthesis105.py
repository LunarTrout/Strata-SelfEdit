from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 105: baseline на 8k-бюджете и отправленная пара (2026-12-13)

`d55595cb4920e5e76ad47373` (три свежих кейса, бюджет 8192, cue в промпте): strict **0/3**, извлечение boxed спасает **1** (`web_of_lies-0` gold `'no, no, no'`). Содержательные ошибки видны: `word_sorting-1` даёт `'justifications, pvc, allot, chauncey, …'` вместо gold `'justifications, pristine'` (перестановка/неверный порядок), `boolean_expressions-0` — `\boxed{A}` при gold внутри строки. Бюджет больше не стена (6718 токенов на boolean ноге).

Отправлена candidate-нога на том же bundle: **`0603b6732c53202fc396a815`** (адаптер `005a14e1…`, состав 27+35, baseline_id `d55595cb…`, wait_seconds 0) → первая пара с квитанцией proof и без budget wall.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))