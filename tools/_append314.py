import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 314: GDN-fit не конструктable из decode.input-пар — ветка закрыта
- Попытка `build_projection_program(op=fit, tensor=blk.22.ssm_out.weight)` на L22-снапшотах
  (rows с decode.input.f32 + terms decode.before.f32, protected input) отклонена:
  «Use exact .before.f32 snapshot paths» ⇒ fit требует, чтобы и source-row были .before.f32,
  а не input-снапшоты; конструкта из доступных decode-пар невозможна.
- Итог GDN-ветки: capture работает без рестарта (урок 312), contrast суб-порогов 0.212
  (урок 313), fit не конструктable (этот урок) ⇒ класс direction-правок закрыт и здесь;
  открытый путь — смена класса mechanism'а вне projection-steering либо ресурс на
  capture-enabled прогон с hidden states и вердикт-контрастом.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 314')