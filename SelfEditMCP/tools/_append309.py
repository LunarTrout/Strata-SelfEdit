import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 309: genuine-gap legs подтверждены на уровне контента (не формат-артефакт)
- Inspection ног триала **ea9fb12d** (tools/_check_gap_legs.py):
  - object_counting-0: content 1365 симв., finish **stop**, не truncated; base вывел
    «Total Sum … **2,016**» против gold **2301** ⇒ арифметическая ошибка, gold отсутствует
  - boolean_expressions-0: content 3844 симв., finish **stop**; base выбрал «**(E)**»
    против gold **(A)** ⇒ неверная логическая оценка, gold отсутствует
  ⇒ оба провала — **настоящие capability gaps**, а не формат/обрезка (усиливает урок 302,
  отделено от формат-артефакта linguini/dyck, уроки 246/301).
- Значение: это единственные подтверждённые genuine-gap кейсы с измеренным spend под wall;
  direction'ы их не флипали (11 точек, урок 308), но они валидна точка для будущих
  mechanism'ов, если появится вердикт-отделимый干预.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 309')