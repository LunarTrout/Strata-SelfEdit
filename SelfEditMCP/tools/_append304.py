import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 304: N=16 на boolean убирает marginal-сепарацию — шум доминирует
- Продолжение урока 303: тот же адаптер **c50c90fe** × scale5 на boolean_expressions-0
  (1614 токенов, gold '(A)' vs alt 'no'), chunk 4096, N=**16**, против random
  (tools/_screen_boolean16.py, артефакт trials/evolution/boolean-gap16.json):
  - real: mean_dd **−0.302**, sd_dd **1.611**
  - random: mean_dd **+0.151**, sd_dd **3.053**
  ⇒ знак real翻转 относительно N=8 (+0.906 → −0.302); разница средних ~0.45 при sd 1.6–3.1
  ⇒ отделимости нет; counted-триал не отправлен.
- Вывод: marginal-сепарация урока 303 была шумовым флуктуацией N=8; при N=16 исчезает —
  подтверждение правила уроков 251/293 (недeterminism chunked prefill доминирует даже
  при сниженном variance-рубке chunk 4096). Класс direction-правок закрыт на 8 точке.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 304')