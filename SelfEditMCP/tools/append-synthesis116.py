from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 116: форматный рычаг измерен — extracted 3/7 против strict 0/7 (2026-12-13)

`9225976eb12c56a247ab52a7` (семь кейсов bbeh-hard, cue + бюджет 8192): строгий `exact_answer` — **0/7**; объявленная проверка boxed-содержимого против неизменного target (`tools/regrade-format-lever.py`) — **3/7** (`time_arithmetic-1`, `web_of_lies-0`, `boolean_expressions-0`). Грейдер `final_line` не помог, потому что обёртка `\boxed{...}` остаётся в строке и normalize снимает скобки только снаружи.

**Вывод:** форматный рычаг даёт **+43 pp** на этом наборе (0/7 → 3/7) без единой weight-правки; содержательный остаток — 4 кейса, где ответ в теле не совпадает с gold. Значит путь к высокому счёту: (a) грейдер должен распаковывать `\boxed{}`, (b)cue обязателен в промптах, (c) weight-адаптеры целить только в эти 4 содержательных провала и доказывать перенос.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))