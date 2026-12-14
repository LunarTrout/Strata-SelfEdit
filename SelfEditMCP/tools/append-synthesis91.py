from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 91: размер смещения вердиктов по архиву (2026-12-13)

Скрипт `tools/archive-extraction-rescue.py` (ноги с gold в bench, извлечение boxed или последней строки): всего 146 таких ног. **Non-pass legs, спасённые извлечением: 19** — tie 9, fail 7, loss 3 → смещение ≈ **13%** от non-pass. Остальные: none 142 (boxed/line не совпадают), pass 25 (line 3, none 22), win 8.

**Вывод:** артефакт извлечения реален, но не доминирует (13% против 87% содержательных провалов). Практическое следствие: в малых пакетах (4–7 кейсов) 1 спасённая нога меняет вердикт → нужно либо объявленный extraction grader в каждом пакете, либо Increase числа ног до мощности (MDE ≈279 токенов / paired margin).

**Правило:** обе цифры (strict и extraction) сообщаются всегда; promotion требует absence of proof и retention; семейственный перекос (word_sorting/web_of_lies) учитывается при выборе инвентаря.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))