import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 281: grounded-финализационный контраст не отделим; 5a6aff41 исчерпан на триалах
- Триал **c5075d736a85969ab8e55e70** (адаптер 5a6aff41, rare-mineral-cheap-capture-v3,
  бюджет 30000) отвергнут: «Diagnostic branch exhausted» ⇒ у адаптера заканчиваются
  counted-ветки; нужен новый mechanism, не доза.
- Новый grounded-контраст из **реального** провала финализации (轨迹 a33e9954: запись
  solution.txt vs таймаут 240 с без сохранения) → адаптер **f31183d007d06db7f82f21cc**
  (L23, difference_norm **1.070** > порога 0.7). Скрин на rare-префиксе (354 токена),
  real vs random × 3 (tools/_screen_rare_final.py, артефакт
  trials/evolution/rare-finalization-screen.json): real KL 0.0106/0.0023/**0.187**,
  random KL **0.290**/0.054/0.059; margin_base 0.06/0.22/1.08 → cand 0.21/0.09/0.23
  ⇒ random местами больше real, знак и величина неустойчивы ⇒ отделимости нет;
  counted-триал не отправлен (экономия ~6 мин на frontier-кейсе).
- Значение: diff_norm выше порога **не гарантирует** вердикт-отделимость (ср. урок 266:
  1.87 дельта без флипа; урок 259: эффект = random).Grounded-пары из финализационного
  провала — новый источник, но пока суб-различим.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 281')