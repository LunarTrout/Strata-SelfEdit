import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 318: GDN-ветка закрыта окончательно — N=16 убивает маргинальную разницу
- Скрин адаптера **10b072c7** (suprathreshold GDN L22, shift 1.141) на multistep префиксе
  с **N=16**, scale 5, chunk 4096, против random той же нормы (tools/_screen_gdn_ms16.py,
  артефакт trials/evolution/gdn-multistep-screen16.json): real mean_dd **−0.116** (sd 1.228)
  против random **−0.236** (sd 1.388) ⇒ разница средних ~0.12 ≈ 0 при sd 1.2–1.4; маргинальная
  разница N=8 (0.95) исчезла с ростом мощности ⇒ counted-триал не отправлен.
- Итог: GDN-ветка закрыта окончательно — суб-пороговые контрасты (0.212, урок 313),
  супрапороговый без значимой отделимости (1.141, N=8 маргинально 0.95; N=16 ≈0, урок 317),
  fit не конструктable (314), multi-position отклонён позиционным гейтом (316).
- Класс direction-правок закрыт на **пятнадцати точках** (13 QSA + 2 GDN) по критерию урока 250;
  открытый путь — смена класса mechanism'а вне projection-steering либо ресурс на
  capture-enabled прогон с hidden states и вердикт-контрастом (уроки 287–318, docs E2/E3).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 318')