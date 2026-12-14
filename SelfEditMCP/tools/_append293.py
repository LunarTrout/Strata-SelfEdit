import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 293: N=8 не убирает шум — sd > |mean|, класс закрыт по дифференциалу
- Адаптер **f31183d0** × scale 5 flip на multistep-префиксе (643 токена, gold «35»),
  real vs random × **8** повторов, метрика diff = margin_cand − margin_base
  (tools/_screen_diff8.py, артефакт trials/evolution/diff-margin-8reps.json):
  - real: mean_diff **+0.445**, sd_diff **0.995**, margin_base 0.182–1.895
  - random: mean_diff **−0.535**, sd_diff **1.320**, margin_base 0.448–2.446
  ⇒ sd превышает |mean| в обоих плечах; различие средних (~0.98) меньше pooled sd (~1.16)
  ⇒ при N=8 отделимости нет; шум (недeterminism chunked prefill, урок 251) доминирует.
- Итог по критерию урока 250 (двигать gold ПРОТИВ альтернативы): ни absolute-сдвиг
  (уроки 290–291), ни дифференциал при N=3 (урок 292), ни N=8 (этот урок) не дают
  статистически отделимого gold-сдвига ⇒ класс direction-правок закрыт на трёх точках
  (dyck passing, rare frontier, multistep gap) и прямой метрике.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 293')