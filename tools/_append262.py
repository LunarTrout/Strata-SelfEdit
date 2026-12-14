import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 262: базовая нога stable-fail подтверждает систематический провал; multistep — бюджет-артефакт
- baseline_trial **20c19e16** (без адаптера, текущий движок, reasoning off): sarc_triples-0
  fail (6 completion токенов), nycc-0 fail (380), multistep_arithmetic-0 fail (**обрыв на
  wall 2048**, 24.8 с) ⇒ 3/3 fail, 30.1 с, 3354 токенов.
- Вывод: контраст для direction существует (base систематически неправ), но ни один из
  51 неиспользованных и 278 использованных адаптеров не даёт флипа; провал multistep
  частично артефакт бюджета (нужен wall >2048), т.е. часть «провалов» — не capability gap.
- Класс direction-правок закрыт: контрольные плечи эквивалентны random (урок 259), пул
  адаптеров sub-noise (уроки 260–261), fork-путь заблокирован parent-гейтом, шум ≥0.7
  измерен (урок 251). Единственное открытое направление: кейс с proven-fail не из-за
  truncation + адаптер с эффект-ом >0.7 — в инвентаре отсутствует.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 262')