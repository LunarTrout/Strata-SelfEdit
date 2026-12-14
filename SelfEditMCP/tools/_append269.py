import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 269: loss на dyck частично truncation-артефакт (candidate обрезан на 512)
- Дифф ног триала **58752d38** (tools/_diff_dyck_legs.py): base — content 1360 симв.,
  finish **stop**, 481 токенов, явная самокоррекция стека; candidate — content 1470,
  finish **length** (truncated), **512 токенов** = wall, галлюцинация ввода («skipped
  characters… hallucinated the input»). ⇒ вердикт loss mixes механизм и бюджет:
  candidate не успел дать финальный ответ в отведённых 512 токенах.
- Вывод: для counted-вердикта на passing-кейсе wall должен быть вышеobserved spend base
  (≥2×), иначе loss не атрибутируется mechanism'у (ср. next_checks самого harness).
- Класс: 23+ counted-триала / 0 wins; первый counted loss теперь частично объяснён
  артефактом, а не только дестабилизацией.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 269')