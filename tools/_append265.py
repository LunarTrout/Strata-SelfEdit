import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 265: контраст доступен, но исчерпанный адаптер нельзя переиспользовать
- Триал **7115815f** (contrast-paired-multistep-dyck, адаптер b10d72c6) отвергнут на
  research_preflight: «Diagnostic branch exhausted. Use verified local evidence for
  transfer or change intervention.» ⇒ gate блокирует повтор исчерпанных адаптеров.
- Итог: контраст win/loss теперь существует (dyck_languages-0 PASS, триал b5ba8a79;
  multistep genuine gap при wall 8192, триал 21d17c46), но для direction нужен НОВЫЙ
  адаптер с эффектом >0.7 — в инвентаре такого нет ( пул 51 неиспользованных sub-noise,
  уроки 260–261; контрольные плечи CAA эквивалентны random, урок 259).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 265')