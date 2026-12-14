from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 84: коррекция аудита — 1 форматный false negative из 3, не 3 (2026-12-13)

Dual baseline `cedeea97d4c3d3e031c8cfe3` (graders exact_answer + final_line) дал детальные сравнения:
- `boardgame_qa-0`: gold 'disproved', last line «Hence the statement is **disproved**.» → **форматный артефакт** (markdown-звёзды + обёртка); это genuine false negative.
- `web_of_lies-0`: gold 'no, no, no'; модель не производит итоговой строки → **содержательный провал**.
- `word_sorting-1`: gold-последовательность иная по порядку (модель вставила 'embark' раньше) → **содержательная ошибка**.

**Коррекция прежнего вывода:** критерий «gold подстрока в content» слишком слаб — частичное совпадение не означает правильный ответ. Реальная доля форматных false negatives на этих трёх кейсах = 1/3; общий строгий аудит (33 hit / 25 miss) нужно пересчитать по правилу «normalized **final_line** == normalized gold», а не по подстроке.

**Правило:** diagnostic-нога должна сравнивать извлечённый ответ, а неpresence gold; иначе она завышает шум и маскирует содержательные провалы. Оракулы не менялись; добавлен только объявленный измеритель.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))