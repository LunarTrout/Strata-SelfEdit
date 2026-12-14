import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 284: пул неиспользованных адаптеров на dyck-gold — real < random, сигнала нет
- Топ-3 неиспользованных rank-1 по |alpha|*norm (все L3, α=8): f71347bd, eb620ef7, af5c4f3d
  проскринены на реальных 4925 токенах dyck-gap с gold '11'/'no', real vs random × 2
  (tools/_screen_dyck_pool.py, артефакт trials/evolution/dyck-pool-screen.json):
  - f71347bd: real «11» 0.314/−0.135; random 1.167/1.530
  - eb620ef7: real −0.256/−0.139; random 1.483/−0.689
  - af5c4f3d: real −0.364/−0.167; random 1.281/−0.252
  ⇒ random systematically больше real ⇒ сигнала нет; counted-триалы не отправлены.
- Итог: и использованный, и неиспользованный пул адаптеров суб-различимы на passing-кейсе
  с настоящими gold (уроки 260–261 на sarc-decode, этот на dyck). Класс direction-правок
  закрыт: 24+ counted-триала / 0 wins; harm-гейт закрыл dose-путь; fork/hidden-states
  заблокированы тройным blocker'ом (255/278/279).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 284')