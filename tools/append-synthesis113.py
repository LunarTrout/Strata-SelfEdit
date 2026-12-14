from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 113: linguini провал — артефакт сравнения, cue спас извлечение (2026-12-13)

`5629bc91562a78a928f5c75b` (cue-вариант, те же target): `linguini-0-cue` выдал **`\boxed{talàm}`**, что визуально равно gold `'talàm'`, но вердикт **fail** → падает нормализация юникода (`à` не приводится к `a`), а не способность. `linguini-1-cue` дал `\boxed{lan^{11}}` против gold `'laːnʔ⁴²'` — реальное расхождение.

Plain-нога (`38999ab9…`) без cue дала 0/2 и gold не в последней строке. Значит на linguini: cue улучшает извлечение (答案 появляется в boxed), а строгий grader всё равно занижает счёт из-за акцентов.

**Правило:** для linguini-подобных кейсов требуется declared tolerant matching (NFKD + removal of diacritics) как **объявленный** грейдер alongside strict; иначе доска (`bench-score.py`) систематически недооценивает семейство и误导 выбор интервенции.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))