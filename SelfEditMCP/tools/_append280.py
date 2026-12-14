import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 280: frontier-префикс rare-mineral — KL-сдвиг ~3× random, вердикт-отделимость не доказана
- Токенизирован task-текст rare-mineral (1153 симв → **354 токенов**,
  trials/tokens/rare-mineral-task.tokens) и проскринен безопасный адаптер **5a6aff41**
  против random той же нормы, 3 повтора каждое плечо (tools/_screen_rare_prefix.py,
  артефакт trials/evolution/rare-prefix-screen.json):
  - real: KL до **0.026**, cos 0.9995, margin_base 0.33, margin_cand 0.13–0.22
  - random: KL 0.0091 / 0.0085 / **0.00083**, cos ≥0.9992
  ⇒ адаптер даёт измеримый сдвиг распределения (~3× random по KL), но без gold-таргетов
  (открытая оптимизационная задача, выдумывать ответ нельзя по EVALUATION.md) вердикт-
  отделимость не установлена; counted-триал не отправлен.
- Значение: на frontier-кейсе, где base решил оптимизацию но провалил финализацию
  (урок 275), intervention меняет распределение, но связь с вердиктом не подтверждена —
  согласуется с lessons 259/271/274 (эффект ≠ перенос).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 280')