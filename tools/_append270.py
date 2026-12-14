import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 270: multi-pair усреднение не даёт сигнала; harm-гейт блокировал одиночную пару
- После counted LOSS триала **58752d38** (адаптер fea9b15d, dyck base pass / cand fail,
  candidate обрезан на wall 512) повтор с тем же адаптером отвергнут: «This intervention
  already caused harm. Change mechanism, not dose.» ⇒ dose-путь закрыт гейтом (как и
  аналитически, уроки 231–234).
- Новый механизм: multi-pair усреднение 3 grounded пар на L23 → адаптер
  **5a6aff41e98e67b37b6b1a3c**, difference_norm **0.398** (vs 0.849 у одиночной пары) —
  пары частично компенсируют друг друга. Точечный скрин на 4925 токенах dyck-gap,
  real vs random × 3 (tools/_screen_dyck_multipair.py, артефакт
  trials/evolution/dyck-multipair-screen.json): дельты «11»/«no» в полосе ±1.04, random
  не меньше real ⇒ сигнала нет; counted-триал не отправлен (экономия ~110 с).
- Попытка L19 отклонена: resident engine captures только L23 («Pass allow_any_layer=True
  … usable once an engine runs on that layer») ⇒ смена слоя требует prepare_engine/рестарта,
  что запрещено protocol'ом окна.
- Итог: harm-гейт + absence сигнала закрывают CAA-ветку на L23; 23+ counted-триала / 0 wins.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 270')