import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 311: shared error локализован — обе ноги boolean дают «(E)», adaptер не меняет вердикт
- Триал **1f0b2afdcea4fdc716b9f535** (case-native адаптер **2e8ca48f**, diff_norm 0.353,
  genuine-gap цель boolean_expressions-0 + passing-контроль dyck): boolean **both_failed**,
  dyck held_out не оценён (`stop_reason: token budget exhausted 4755/4000`, partial),
  wins 0, 26.0 с ⇒ 13-я точка закрытия класса на counted-уровне.
- Дифф ног (`tools/_diff_gap_legs.py`): base content 2708 симв., finish stop, 968 токенов →
  «**Answer:** (E)»; candidate 1951 симв., finish stop, 615 токенов → «**Correct Answer:** (E)»
  ⇒ **shared error**: обе ноги одинаково выбирают (E) против gold (A); адаптер сократил
  reasoning (968→615 токенов) но не изменил вердикт ⇒ direction не влияет на logical evaluation.
- Вывод: genuine-gap кейс имеет устойчивую ошибку (E), не флипаемую проверенными direction'ами;
  класс direction-правок закрыт и на counted-уровне (13 точек).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 311')