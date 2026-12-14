import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 296: безопасный адаптер 5a6aff41 при chunk 4096/N=8 — не отделим (4-я точка)
- Протокол урока 294–295 (dyck-gap 4925 токенов, gold '11'/'no', chunk **4096**, N=**8**)
  применён к безопасному адаптеру **5a6aff41** × scale 5 (tools/_screen_safe_diff8.py,
  артефакт trials/evolution/safe-diff-chunk4k.json):
  - real: mean_diff **−0.030**, sd_diff **0.262**, margin_base 0.564–1.546
  - random: mean_diff +0.048, sd_diff **0.204**, margin_base 0.776–1.210
  ⇒ разница средних ~0.08 ≪ sd; отделимости нет.
- Итог: четыре независимые точки (dyck passing ×2 адаптера, rare frontier, multistep gap)
  и прямая дифференциальная метрика при сниженном шуме подтверждают закрытие класса
  direction-правок по критерию урока 250; counted-триалы не отправлены (экономия ресурсов).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 296')