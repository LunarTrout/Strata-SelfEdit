import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 308: пул неиспользованных адаптеров на web_of_lies — знак плавает, 11-я точка
- Топ-3 неиспользованных rank-1 (все L3, α=8: f71347bd, eb620ef7, af5c4f3d) проскринены
  на screen-web_of_lies-0 (385 токенов, gold yes/no), chunk 4096, N=**4**, real vs random
  (tools/_screen_wol_pool.py, артефакт trials/evolution/wol-pool-screen.json):
  - f71347bd real: yes −0.603/+0.572/−0.576/+0.141; no −0.953/−0.007/+0.354/+1.540
  - eb620ef7 real: yes −0.391/+0.891/−0.624/+0.879; no −0.616/+0.480/+0.321/+0.595
  - af5c4f3d real: yes −0.642/+0.277/−0.083/+0.467; no −0.061/−0.273/−1.362/+0.661
  ⇒ знак и величина плавают внутри плеча; отделимости нет; counted-триалы не отправлены.
- Итог: **одиннадцать независимых точек** (L23 ×8 включая case-native и пул, L19 отклонён
  валидацией) подтверждают закрытие класса direction-правок по критерию урока 250;
  ресурс counted-триалов не потрачен зря.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 308')