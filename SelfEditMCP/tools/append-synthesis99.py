from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 99: нормализационный артефакт узкий (2026-12-13)

`tools/nonascii-gold-audit.py`: не-ASCII gold всего в **2 кейсах** — `linguini-0` 'talàm', `linguini-1` 'laːnʔ⁴²'; на них 5 ног (fail 3, both_failed 2). Значит класс «акценты ломают normalize» реален, но мал и не объясняет общий заниженный baseline; основной артефакт — **извлекаемость** (boxed/final line), измеренный как 19/146 в архиве и 4/6 в сбалансированном пакете.

**Правило:** для linguini-кейсов объявлять tolerant matching или извлечение с нормализацией юникода; target не менять. Остальные пакеты требуют только extraction-ноги.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))