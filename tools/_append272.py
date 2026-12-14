import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 272: сравнение плеч на идентичном префиксе (handoff LOGIC-FORK-PI) — шум доминирует и на 351 токене
- Общая префиксная часть pair17-fail/success = **351 токенов** (из 851/513); прогон
  tools/_fork_arms.py на этом префиксе, плечи bare(identity)/sham/real/rollback × 2
  повтора, L23, таргеты yes/no (артефакт trials/evolution/fork-arm-repeatability.json):
  - bare: yes +0.485 / −0.633 (KL 0.058/0.050)
  - sham: yes −2.991 / +0.668 (KL 0.232/0.171)
  - real: yes −1.467 / +2.380 (KL 0.076/0.005)
  - rollback: yes −2.923 / +1.392 (KL 0.053/0.165)
  ⇒ разброс внутри плеча (до 3.9 логита) превышает любые межплечевые differences; KL до
  0.23 у sham больше, чем у real ⇒ «эффект» плеча неотличим от шума.
- Вывод: предписанный handoff-протокол «измерь повтор bare/sham/нейтральный/донор/rollback
  в обоих порядках» на дешёвых префиллах не различим — порог различимости ≥0.7 (урок 251)
  не достигается даже на 351 токене; counted-триалы для разделения плеч потребовали бы
  ~5×110 с и всё равно утонули бы в вердикт-шуме (flip-rate 0.333).
- Грабля: fast-loop без --proposal возвращает пустой список кандидатов → нужен zero-left
  identity-proposal как плечо «bare».
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 272')