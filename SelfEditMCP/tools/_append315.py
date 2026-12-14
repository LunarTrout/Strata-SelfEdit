import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 315: GDN-адаптер 5a62aad1 не отделим на boolean — 14-я точка закрытия
- GDN L22-контраст (proposal gdn-l22-contrast, tensor blk.22.ssm_out.weight) упакован в
  адаптер **5a62aad1ccb15796965ebf13**; скрин delta-diff на boolean_expressions-0 префиксе
  (1614 токенов, gold '(A)' vs alt 'no'), scale 5, chunk 4096, N=**8**, против random
  той же нормы (tools/_screen_gdn_bool2.py, артефакт trials/evolution/gdn-boolean-screen.json):
  - real: mean_dd **+0.288**, sd_dd **3.283**
  - random: mean_dd −1.032, sd_dd **2.035**
  ⇒ разница средних ~1.32 при sd 2.0–3.3; отделимости нет; counted-триал не отправлен.
- Итог: **четырнадцать независимых точек** (13 QSA + первая GDN) подтверждают закрытие
  класса direction-правок по критерию урока 250; GDN-ветка technically open (capture без
  рестарта) но signal-poor; ресурс counted-триалов не потрачен зря.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 315')