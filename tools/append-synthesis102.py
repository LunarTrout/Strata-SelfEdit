from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 102: скрининг 40 префиксов за ~40 с и movability-признак (2026-12-13)

`tools/screen.py` (fresh-префиксы + force-opener «The answer is (»): **8 кейсов × (base + 4 кандидата) = 40 строк за ~40 с**; APPLIED 28/40 (guard KL>1e-5 отклоняет 12 закэшированных), «gold logit up» в 12 из 28.

`tools/screen-summary.py` сверил с архивными вердиктами: позиция gold при force-opener (`rank_before`) работает как признак movability — `web_of_lies-1` rank 0 и `boolean_expressions-0` rank 0 (модель уже коммитит gold → правка меняет margin, но не вердикт), `boardgame_qa-0` rank 4, `time_arithmetic-0` rank 47 (не коммитит → не «movable» в этом измерении), `word_sorting-1` rank 17.

**Правило для пайплайна:** кандидат оценивается только там, где `rank_before` мал И `applied`; иначе строка неинформативна. Доза/знак выбираются по d_gold на train-кейсах, тест — отдельный набор (защита от contamination).
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))