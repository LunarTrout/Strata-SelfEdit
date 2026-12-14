import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 261: пул неиспользованных адаптеров закрыт — random ≥ real
- Скрин 3 топовых неиспользованных rank-1 адаптеров (все L3): 4def4bf3 (α=16),
  032c1194 (α=16), a6d3b7e1 (α=−10) на sarc-decode, real+random, 3 повтора
  (`tools/_screen_unused_batch.py`, артефакт trials/evolution/unused-batch-screen.json):
  - 4def4bf3: real −0.24/+0.36/+0.69; random +0.19/−0.30/−0.15
  - 032c1194: real −0.38/−0.01/−0.42; random −0.89/+0.25/+0.11
  - a6d3b7e1: real +0.12/+0.24/+0.35; random −0.72/−0.56/+0.23
  Все |Δ| < 0.7 (полоса урока 251), знак плавает, **random часто больше real** ⇒
  нет mechanism-специфичного сигнала; пул закрыт вместе с f3e58e6b (урок 260).
- Итог класса direction-правок: 22+ counted-триала / 0 wins; контрольные плечи
  эквивалентны random (урок 259); fork-путь заблокирован parent-гейтом; перебор пула
  нерационален (~7–8 с/прогон, урок 258). Единственное открытое направление — создание
  контраста через capture-enabled paired-trial с систематически passing candidate.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 261')