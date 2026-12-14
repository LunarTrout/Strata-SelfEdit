from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 73: первый movability-профиль на реальных кейсах (2026-12-13)

Инструменты: `tools/normalize-tokens.py` (ids → comma-separated) + `answer_margin` с letters ["A","B"] (yes/no формат кейсов). Замеры одного prefill'а каждый:
- `web_of_lies-1` (749 токенов): logits A=14.4155, B=14.2512 → **margin 0.1643**, top A, артефакт `trials/projection/2cca943d…/output/margin.logits`;
- `word_sorting-1` (170 токенов): A=15.9508, B=15.0314 → **margin 0.9194**, артефакт `e9b3da83…`;
- `time_arithmetic-1` (385 токенов): A=16.1863, B=14.8591 → **margin 1.3273**, артефакт `bd4aca12…`.

**Вывод:** фильтр различает кейсы по commitment (0.16 vs 1.33) → `web_of_lies-1` является самым movable из трёх, что согласуется с его статусом both_failed в архиве (3 cells). Это дешёвый предпрогонный отбор: работать на кейсах с низким margin, не тратить proony на saturated.

**Ограничение:** margin — categorical proxy (часть 69), количественные выводы остаются за trials с MDE ≈279 токенов.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))