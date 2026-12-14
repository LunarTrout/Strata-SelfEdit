from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 86: основной класс провалов — «нет извлекаемого ответа» (2026-12-13)

`tools/substantive-failure-taxonomy.py` по non-pass ногам с gold: **no_answer 71**, gold_in_body 9. Топ-кейсы: `word_sorting-0` (19), `web_of_lies-0` (19), `word_sorting-1` (10), `web_of_lies-1` (9), `linguini-0` (6), `dyck_languages-0` (3), `multistep_arithmetic-0`/`time_arithmetic-0` (2 each).

**Интерпретация:** доминирующий класс — модель не производит строку, совпадающую с gold по правилам извлечения (ни final_line, ни тело). Это **структурно-форматный** провал, а не «не знает ответа»; он согласуется с Format Tax и с наблюдением harness'а о unwrapping. Перекос на двух кейсах (word_sorting/web_of_lies = 57 из 80) значит, что вердикт-сетки на 4–7 кейсах определяются одним семейством → нужен баланс семейств в пакете.

**Следствие для boost-класса:** кандидат должен улучшать либо содержательный вывод, либо формулировку; измерять это можно dual-грейдером (exact_answer + final_line) как объявленным измерителем шума, а не как сменой оракула.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))