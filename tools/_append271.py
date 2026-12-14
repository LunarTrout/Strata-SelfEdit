import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 271: direction из измеренного эффекта вмешательства — rejected дешёвым скрином
- Новый механизм (не средние активации): contrast_proposal на снапшотах одного ранa
  **399d5b2f** (base.before vs patch.before, L23, те же токены) → proposal gain 16.19,
  relative_output_shift 1.11 (> порога 0.7) → адаптер **f45995e3478009f6c2c0c413**
  (trials/evolution/effect-direction-l23-v2.proposal.json, lefts 2048 / rights 4096).
- Точечный скрин на реальных 4925 токенах dyck-gap, real vs random × 3
  (tools/_screen_effect_direction.py, артефакт trials/evolution/effect-direction-screen.json):
  real «11» 0.027/0.327 (+ ещё один прогон), «no» −0.284/0.216; random «11» −1.301/+1.245/−0.509
  ⇒ **random больше real**, сигнала нет; counted-триал не отправлен (экономия ~110 с).
- Грабли: contrast_proposal требует `.before.f32` source/donor и конвертации `.input.u16`
  (tools/u16_to_f32_inputs.py по файлам, не по каталогу); pack_factored_adapter принимает
  формат {rank, tensor, lefts, rights}, а не hand_contrast {left, right}.
- Итог: механизм «эффект-направления» отклонён на дешёвом скрине; класс direction-правок
  закрыт (23+ counted-триала / 0 wins, harm-гейт на fea9b15d, multi-pair без сигнала).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 271')