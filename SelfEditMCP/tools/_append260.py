import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 260: инвентарь — 51 неиспользованный rank-1 адаптер; точечный скрин топа даёт шум
- Из 329 адаптеров **51 ни разу не попал в counted-триалы** (tools/_list_unused_rank1.py);
  топ по |alpha|*norm: f3e58e6b (L3, α=20), 4def4bf3 (α=16), 032c1194 (α=16), a6d3b7e1 (α=10).
- Точечный скрин f3e58e6b vs random-контроль на sarc-decode (621 токенов), 3 повтора:
  дельты «1»/«0» ≈ +0.20/−0.41/−0.38 и +0.20/−0.47/−0.31 ⇒ все |Δ| < 0.7 (полоса урока 251),
  знак плавает ⇒ внутри шума, как generic perturbation (урок 259).
- Вывод: неиспользованный пул не содержит сигнала выше шума; перебор пула нерационален
  (урок 258: ~7–8 с/прогон). Класс direction-правок закрыт: 22+ counted-триала / 0 wins,
  контрольные плечи эквивалентны random, fork-путь заблокирован parent-гейтом.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding="utf-8") as f:
    f.write(entry)
print('appended 260')