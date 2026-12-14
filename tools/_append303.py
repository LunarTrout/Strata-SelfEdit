import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 303: genuine-gap скрин — object_counting не заскоринен, boolean marginal
- Токенизированы genuine-gap префиксы: object_counting-0 **4048** токенов,
  boolean_expressions-0 **1614** токенов (chunk 4096). Адаптер **c50c90fe** × scale 5,
  delta-diff = delta(gold) − delta(alt), N=**8**, против random той же нормы
  (tools/_screen_genuine_gap.py, артефакт trials/evolution/genuine-gap-screen.json):
  - object_counting gold '2301' vs alt '2300': real mean_dd **0.0**, sd 0.0; random 0.0/0.0
    ⇒ таргеты не заскорингены (строки неpresent в logits как exact targets) — дефект
      метрики для числовых gold; нужен другой способ оценки (generate+grade).
  - boolean gold '(A)' vs alt 'no': real mean_dd **+0.906** (sd 1.67); random **−1.001**
    (sd 1.86) ⇒ разница средних ~1.9 при sd ~1.7 — **marginal** превышение порога 0.7,
    знак стабилен внутри плеча (real positive, random negative), но sd велик ⇒ counted-
    триал не отправлен (риск噪声-флипа); требует подтверждения N↑ или другого адаптера.
- Значение: первая точка, где real/random mean разошлись больше sd; но object_counting
  показывает, что delta-diff метрика не работает на числовых gold — lesson для будущих
  скринов (использовать только строковые gold или generate+grade).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 303')