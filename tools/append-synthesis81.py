from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 81: само-аудит аудита — строгий подсчёт даёт 57%, не 77% (2026-12-13)

Проблема предыдущей цифры: gold-строки длиной 1–2 символа ('7', '(E)') совпадают случайно. `tools/false-negative-audit-strict.py` фильтрует по нормализованной длине gold ≥ 6: **hit = 33, miss = 25** → **57%** не-pass ног содержат правильный ответ; топ-кейсы: `web_of_lies-0` (16), `word_sorting-1` (8), `boardgame_qa-0` (4), `web_of_lies-1` (3), `time_arithmetic-0` (2).

Проверка контекста (`tools/inspect-false-negatives.py`) показывает оба класса ошибок одновременно: явные false negatives (`boolean_expressions-0`: «## Answer: (E)» при gold '(E)', tie) и ложные совпадения (`word_sorting-0`: цифра '7' внутри рассуждения при gold '7').

**Вывод:** риск смещения вердиктов реален, но величина должна сообщаться со стандартом (strict-length filter); diagnostic-нога relaxed extraction нужна прежде всего для `web_of_lies-*`, `word_sorting-1`, `boardgame_qa-0`. Оракул не меняется; добавляется объявленный измеритель и обе цифры в отчёте.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))