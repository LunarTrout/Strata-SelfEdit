import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 255: fork_workspace_trial заблокирован parent-согласованием
- Попытки фрка триала 54d10c9b (capture-enabled): checkpoint 5 недоступен; checkpoint 0
  требует branches observed+intervention+control с независимыми grader'ами; с adapter
  87735e7d — «parent_id differs from the candidate artifact's declared parent».
- Вывод: контраст win/loss на общем префиксе через фрг невозможен, пока candidate-нога
  триала не отличается от base по вердикту (урок 237: фрг наследует один parent).
  Такого триала в инвентаре нет (все кандидаты 0 wins) ⇒ источник grounded-скрытых состояний
  закрыт protocol'ом, а не отсутствием усилий.
- Класс direction-правок официально исчерпан: 22 counted-триала, 0 wins; шум измерен
  (порог ≥0.7); совпадает с ресёрчем (magnitude≠effect, SV не обобщаются).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 255')